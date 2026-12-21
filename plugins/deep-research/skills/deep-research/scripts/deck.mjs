import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
const [file,dest,stage,runtime,skill]=process.argv.slice(2);
process.env.RUNTIME_NODE_MODULES=runtime+'/node/node_modules';
const req=createRequire(runtime+'/node/package.json');
const {Presentation,PresentationFile}=await import(req.resolve('@oai/artifact-tool'));
const kit=skill+'/container_tools/';
const {resolvePresentationFont,makeSpeakerNotesParagraphs,applyPresentationChartFont,finalizePresentation}=await import(kit+'artifact_tool_utils.mjs');
const {defineLayoutSlot,fillLayoutSlot,addSlideNumber}=await import(kit+'native_layout_slots.mjs');
const d=JSON.parse(await fs.readFile(file,'utf8'));
const font=resolvePresentationFont({fontFamily:'PingFang TC'}),fontPolicy={basis:'design',families:[font]};
const pres=Presentation.create({slideSize:{width:1280,height:720}});
const ink='#142F43',accent=d.color||'#006D66',muted='#466070',white='#FFFFFF';
const pos=(left,top,width,height)=>({left,top,width,height});
const style=(size,color=ink,bold=false,rest={})=>({fontSize:size+'pt',typeface:font,color,bold,insets:0,verticalAlignment:'middle',alignment:'left',wrap:'square',...rest});
function text(s,name,value,position,style){
 const t=s.shapes.add({name,geometry:'textbox',position,fill:'none',line:{fill:'none',width:0,style:'solid'}});
 t.text=value;t.text.style=style;return t;
}
const master=pres.masters.add('Research');
const body=pres.layouts.add('Evidence');body.setParentLayoutId(master.id);
const slots=[['Title','title',pos(68,42,1150,71),style(32,ink,true)],['Subtitle','subtitle',pos(70,128,1140,66),style(19,muted)],['Source','body',pos(70,647,1050,48),style(10.5,muted,false,{italic:true})]].map(([name,type,position,style],index)=>defineLayoutSlot(body,{name,type,index,position,style}));
addSlideNumber(master,{position:pos(1140,649,70,44),style:style(11,muted,false,{alignment:'right'})});
const coverlayout=pres.layouts.add('Title page');coverlayout.setParentLayoutId(pres.masters.add('Cover').id);
const cover=pres.slides.add({layoutId:coverlayout.id});cover.background.fill=ink;
text(cover,'Series',d.edition,pos(77,62,850,55),style(18,'#9BDDD5',true));
text(cover,'Title',d.title,pos(74,210,1140,134),style(d.title.length>15?43:52,white,true));
text(cover,'Subtitle',d.subtitle,pos(79,363,1112,102),style(23,'#D2E4F1'));
text(cover,'Date',d.date,pos(79,584,720,52),style(16,'#9BDDD5',false,{italic:true}));
const refs=t=>[...new Set(Array.from(t.matchAll(/\[(\d+)\]/g),m=>Number(m[1])-1))].map(i=>d.sources[i]);
const clean=s=>s.replace(/\[\d+\]/g,'').trim();
function notes(s,cues,sources){s.speakerNotes.text=makeSpeakerNotesParagraphs({cues:cues.map(clean),sources:sources.map(r=>r[1]+' '+(r[2].startsWith('#local-')?d.exhibits[r[2].slice(7)]:r[2]))})}
notes(cover,[d.summary],refs(d.summary));
const tables=[],charts=[],chartSources={};
for(const [i,p] of (d.slides??d.pages).entries()){
 const slide=pres.slides.add({layoutId:body.id});slide.background.fill=white;
 const src=refs(p.body+(p.figure_sources??[]).map(n=>'['+n+']').join(''));
 const credits=src.map(a=>a[0]).join(', ');
 [p.title,p.sub,'資料來源  '+credits].forEach((v,j)=>fillLayoutSlot(slide,slots[j],v));
 text(slide,'Panel heading',p.exhibit,pos(70,204,735,55),style(17,ink,true));
 const rows=p.rows.map(r=>r.map(v=>v==null?"—":String(v))),data=rows.slice(1);
 if(['pie','line','bar'].includes(p.type)){
   const colors=['#08695F','#3876AE','#D98632','#8558A5','#B44657','#639389'];
   const pie=p.type==='pie',line=p.type==='line',values=data.map(r=>Number(r[1]));
   const labels={fontSize:'13pt',color:ink};
   const series={name:p.exhibit,values,fill:accent};
   if(pie)series.points=values.map((_,idx)=>({idx,fill:colors[idx]}));
   if(line)Object.assign(series,{line:{style:'solid',fill:accent,width:3},marker:{symbol:'circle',size:7,fill:accent}});
   const options=pie?{
    legend:{position:'right',textStyle:labels},
    dataLabels:{showPercent:true,showValue:false,position:'outEnd',numberFormatCode:'0.0%',textStyle:labels}
   }:{
    ...(line?{lineOptions:{smooth:false}}:{barOptions:{direction:'column',grouping:'clustered'}}),
    dataLabels:{showValue:values.length<=10,position:line?'top':'outEnd',textStyle:labels},
    xAxis:{textStyle:labels,tickLabelPosition:'low'},
    yAxis:{...(!line?{min:Math.min(0,...values),...(Math.max(...values)<0?{max:0}:{})}:{}),textStyle:{fontSize:'11pt',color:muted},majorGridlines:{style:'solid',fill:'#DDE8EC',width:1}}
   };
   const chart=slide.charts.add(p.type,{position:pos(60,270,718,326),categories:data.map(r=>r[0]),series:[series],hasLegend:pie,...options});
   applyPresentationChartFont(chart,{fontFamily:font});charts.push(i+2);
   chartSources['ppt/charts/chart'+charts.length+'.xml']=src.map(r=>r[1]+' '+r[2]).join(' / ');
 } else if(p.type==='flow'){
   const box=(name,geometry,value,x,y,w,h,fill,color=ink)=>{
    const node=slide.shapes.add({name,geometry,position:pos(x,y,w,h),line:{fill:'none',width:0,style:'solid'},fill});
    if(value){node.text=value;node.text.style=style(15,color,true,{alignment:'center',insets:4})}
   };
   const branch=rows[0].length===3, h=334/data.length;
   if(h<54)throw new Error('split long slide workflows into shorter paths');
   const common=branch&&data.every(r=>r[0]===data[0][0]);
   if(common)box('Source','roundRect',data[0][0],70,266+h/2-27,206,388-h,ink,white);
   data.forEach(([a,b,c],j)=>{
    const y=266+j*h,mid=y+h/2;
    if(branch){
     if(!common)box('From '+j,'roundRect',a,70,mid-26,206,52,ink,white);
     box('Branch '+j,'rightArrow',b,286,mid-27,255,54,'#D7ECE9');
     box('To '+j,'roundRect',c,554,mid-27,218,54,accent,white);
    }else{
     box('Step '+j,'roundRect',a,70,y+5,225,h-24,accent,white);
     if(j<data.length-1)box('Next '+j,'downArrow','',168,y+h-17,28,20,'#557B88');
     text(slide,'Explanation '+j,b,pos(327,y,442,h-10),style(15,ink));
    }
   });
 } else {
   const heat=p.type==='heatmap',n=rows.length,c=rows[0].length,h=Math.min(77,(heat?277:330)/n);
   if(heat)text(slide,'Scale','顏色越深代表數值越高　— 缺值',pos(70,563,710,40),style(12,muted));
   let tab=slide.tables.add({left:70,top:276,width:710,height:h*n,rows:n,columns:c,values:rows});
   tab.borders.assign({style:'solid',fill:'#FFFFFF',width:2});
   for(let a=0;a<n;a++){tab.rows[a].height=h;for(let b=0;b<c;b++){
    let cell=tab.getCell(a,b);cell.fill=a?(a%2?'#EBF2F3':'#F6F8F9'):ink;
    const shade=heat&&a&&b?p.shades[a-1][b-1]:null;
    if(shade)cell.fill=shade[0];
    let right=b>0&&data.every(r=>/^[−+\d(\-]/.test(r[b]));
    cell.text.style=style(rows[a][b].length>11?13:14.5,shade?shade[1]:a?ink:white,!a||!b,{alignment:right?'right':'left',insets:6});
   }}tables.push(i+2);
 }
 text(slide,'Finding',p.focus,pos(832,263,385,112),style(p.focus.length>8?25:30,accent,true));
 text(slide,'Explanation',p.take,pos(835,390,370,207),style(18,ink,false,{verticalAlignment:'top'}));
 notes(slide,p.body.split('\n').filter(t=>clean(t)),src);
}
const candidatePath=stage+'/draft.pptx';
await (await PresentationFile.exportPptx(pres)).save(candidatePath);
const {execFileSync}=await import('node:child_process');
if(charts.length) execFileSync(runtime+'/python/bin/python3',[import.meta.dirname+'/workbook.py',candidatePath,font],{input:JSON.stringify(Object.values(chartSources))});
await finalizePresentation({workspaceDir:path.dirname(path.dirname(dest)),candidatePath,finalPath:dest,pythonExecutable:runtime+'/python/bin/python3',integrityValidatorPath:kit+'inspect_presentation_package_integrity.py',layoutValidatorPath:kit+'inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...tables.flatMap(n=>['--require-native-table-slide',String(n)])],requiredNativeTableOwnerSlides:tables,requiredNativeChartOwnerSlides:charts,...(charts.length?{materializeLiteralChartWorkbooks:true}:{}),fontPolicy,verifyArtifactToolImport:true,receiptPath:stage+'/validation.json'});
console.log(dest);
