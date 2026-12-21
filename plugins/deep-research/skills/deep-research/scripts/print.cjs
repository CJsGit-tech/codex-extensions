// Render an in-memory manuscript. No network, no persistent browser profile.
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path');
(async()=>{
 const {markup,css,layouts}=JSON.parse(fs.readFileSync(0,'utf8'));
 const browser=await chromium.launch(process.env.DR_CHROME?{executablePath:process.env.DR_CHROME}:{channel:'chrome'});
 try {
  const page=await browser.newPage({offline:true});
  await page.route('**/*',route=>route.abort());
  await page.emulateMedia({media:'print'});
  await page.setContent(markup);
  await page.addStyleTag({path:path.join(__dirname,'print.css')});
  if(css)await page.addStyleTag({content:css});
  await page.evaluate(async layouts=>{
   document.querySelector('#sources').hidden=false;
   document.querySelectorAll('.tabs, .kn-tools, #sources li div').forEach(el=>el.remove());
   // A printed question index links back to the evidence instead of inert controls.
   const map=document.querySelector('#map');
   map.querySelectorAll('details').forEach(el=>{
    const link=el.querySelector('a[href^="#sec"]');
    const a=document.createElement('a');
    a.textContent=el.querySelector('summary').textContent;
    a.href=link.getAttribute('href');a.className='entry';el.replaceWith(a);
   });
   document.querySelectorAll('.lab').forEach(box=>{
    const r=box.querySelector('input'), table=document.createElement('table');
    const head=table.createTHead().insertRow(),body=table.createTBody();
    head.insertCell().textContent=box.querySelector('label').firstChild.textContent;
    const values=[...box.querySelectorAll('strong')];
    for(const v of values)head.insertCell().textContent=v.parentNode.firstChild.textContent+v.nextSibling.textContent;
    for(const x of new Set([+r.min,+r.value,+r.max])){
     const row=body.insertRow();row.insertCell().textContent=x;
     for(const v of values)row.insertCell().textContent=(v.dataset.a*x+Number(v.dataset.b)).toFixed(2);
    }
    box.replaceWith(table);
   });
   await document.fonts.ready;
   for(const [i,layout] of layouts.entries()){
    const section=document.querySelector('#sec'+(i+1)),fig=section.querySelector('figure');
    section.querySelector('small').style.display='block';
    if(!fig)continue;
    const chart=fig.querySelector('[data-chart]');
    const type=chart.dataset.chart;
    const body=document.createElement('div');body.className='prose';
    while(fig.nextSibling)body.append(fig.nextSibling);
    section.append(body);
    const paired=(layout==='paired'||(!layout&&['pie','bar','line'].includes(type)&&body.textContent.length>125));
    if(paired){
     section.classList.add('paired');
     if(fig.scrollWidth>fig.clientWidth+1||fig.querySelector('.dr-scroll')?.scrollWidth>fig.clientWidth+1)section.classList.remove('paired');
    }
    if(!section.classList.contains('paired')&&(layout==='columns'||(!layout&&body.textContent.length>240)))body.classList.add('columns');
    for(const plot of fig.querySelectorAll('.dr-plot')){
     if(plot.scrollWidth>plot.parentNode.clientWidth+1){
      const table=chart.querySelector('details table');
      if(table)chart.replaceChildren(table);
     }
    }
   }
   for(const section of document.querySelectorAll('section[id^="sec"]')){
    const heading=section.querySelector('h2'),num=section.querySelector('small');
    if(num && heading)heading.prepend(num);
   }
  },layouts);
  const data=await page.pdf({format:'A4',preferCSSPageSize:true,printBackground:true,tagged:true,outline:true});
  process.stdout.write(data);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
