"""Bind one MCP Apps frame to one stored diagram, via the parent host only."""

import json
from pathlib import Path

ROOT = Path(__file__).parent
VERSION = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())["version"]
RESOURCE = {
    "uri": "ui://diagram-studio/editor-v2",
    "name": "Diagram Studio",
    "mimeType": "text/html;profile=mcp-app",
}


LAUNCHER = dict(RESOURCE, uri="ui://diagram-studio/launch-v2", name="Edit diagram")


class Conflict(ValueError):
    """A panel tried to overwrite a newer local revision."""


def resource(method, params):
    if method == "resources/list":
        return {"resources": [RESOURCE, LAUNCHER]}
    if method == "resources/templates/list":
        return {"resourceTemplates": []}
    if method == "resources/read" and params.get("uri") in (RESOURCE["uri"], LAUNCHER["uri"]):
        html = (ROOT / "editor.html").read_text(encoding="utf-8")
        launch = params["uri"] == LAUNCHER["uri"]
        if launch:
            html = html.replace("<body>", '<body class="waiting"><button id="launch">在側欄編輯</button>')
        # Ship the module editor in the same offline resource. Only trusted
        # packaged assets enter the template. Graph data arrives via the bridge.
        modules = ROOT / "modules"
        def asset(name):
            return (modules / name).read_text(encoding="utf-8")
        panel = "<style>" + asset("panel.css") + "</style>" + asset("panel.html")
        scripts = ("icons.js", "routes.js", "model.js", "export.js", "workspace.js")
        html = html.replace("<!-- MODULE_PANEL -->", panel).replace(
            "/* MODULE_SCRIPT */", "\n".join(map(asset, scripts)))
        return {"contents": [{
            **(LAUNCHER if launch else RESOURCE),
            "text": html.replace("<head>", "<head>" + BRIDGE.replace("__VERSION__", VERSION), 1),
            "_meta": {"openai/ui": {
                "availableDisplayModes": ["fullscreen", "inline"],
                "preferredDisplayMode": "inline" if launch else "fullscreen",
            }},
        }]}


BRIDGE = """
<script>
(() => {
  let seq=0, origin='*', handshake, closed=false, select;
  let currentView;
  const selected=new Promise(resolve=>{select=resolve});
  const pending=new Map();
  const post=msg=>parent.postMessage({jsonrpc:'2.0', ...msg}, origin);
  function request(method,params) {
    const id=++seq;
    return new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>{pending.delete(id);reject(Error('Host unavailable'))},10000);
      pending.set(id,reply=>{
        clearTimeout(timer);
        if(reply.error) reject(Error('Host request failed'));
        else resolve(reply.result);
      });
      post({method,params,id});
    });
  }
  function safeArea(ctx) {
    const insets=ctx?.safeAreaInsets;
    if(insets) document.documentElement.style.padding=['top','right','bottom','left']
      .map(edge=>Math.max(0,Number(insets[edge])||0)+'px').join(' ');
  }
  addEventListener('message',event=>{
    const msg=event.data;
    if(event.source!==parent || msg?.jsonrpc!=='2.0' || closed) return;
    if(origin!=='*' && origin!==event.origin) return;
    const key=msg.method==='ui/notifications/tool-input' ? msg.params?.arguments?.view :
      msg.method==='ui/notifications/tool-result' ? msg.params?._meta?.view : null;
    if(typeof key==='string' && key && currentView!==key) {
      const changed=!!currentView;
      currentView=key;
      select(key);
      if(changed) window.dispatchEvent(new Event('diagram-batch'));
    }
    if(msg.method==='ui/notifications/host-context-changed') safeArea(msg.params);
    if(msg.method==='ui/resource-teardown') {
      closed=true;
      pending.forEach(done=>done({error:true}));
      pending.clear();
      post({id:msg.id,result:{}});
      return;
    }
    if(msg.method || !pending.has(msg.id)) return;
    if(event.origin && event.origin!=='null') origin=event.origin;
    pending.get(msg.id)(msg);
    pending.delete(msg.id);
  });
  async function connect() {
    const result=await request('ui/initialize',{
      appInfo:{name:'Diagram Studio',version:'__VERSION__'},
      protocolVersion:'2026-01-26',appCapabilities:{availableDisplayModes:['fullscreen','inline']}
    });
    post({method:'ui/notifications/initialized',params:{}});
    const context=result.hostContext;
    safeArea(context);
    const button=document.getElementById('launch');
    async function expand() {
      let inline=context?.displayMode==='inline';
      if(inline && context.availableDisplayModes?.includes('fullscreen')) {
        try { inline=(await request('ui/request-display-mode',{mode:'fullscreen'}))?.mode!=='fullscreen'; }
        catch { /* Keep editing in the host frame if expansion is declined. */ }
      }
      if(inline) post({method:'ui/notifications/size-changed',params:{height:640}});
      document.body.classList.remove('waiting');
      if(button) button.hidden=true;
      window.dispatchEvent(new Event('diagram-open'));
    }
    if(button){
      button.onclick=expand;
      post({method:'ui/notifications/size-changed',params:{height:44}});
    } else expand();
    return Promise.race([selected,new Promise(resolve=>
      setTimeout(()=>resolve(undefined),250))]);
  }
  async function call(name,args) {
    if(!handshake) handshake=connect().catch(error=>{handshake=null;throw error});
    await handshake;
    const view=currentView;
    if(closed) throw Error('Editor closed');
    const result=await request('tools/call',{name,arguments:{view,...args}});
    if(result.isError) throw Object.assign(Error(result.content?.[0]?.text || 'Diagram unavailable'),
      {code:result.structuredContent?.code});
    return result.structuredContent;
  }
  window.diagramHost={
    list:()=>call('diagram_list',{}),
    read:view=>call('diagram_read',{view}),
    save:(view,graph,revision)=>call('diagram_save',{view,graph,revision})
  };
})();
</script>
"""
