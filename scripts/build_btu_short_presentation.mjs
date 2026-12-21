// Artifact Session callback. Content is kept separately for review and reuse.
export async function buildSlides({ presentation, input }) {
  const { slides, start, end } = input;
  const ink = '#143D34', text = '#253D37', muted = '#547267', accent = '#137C55';
  function box(s, value, left, top, width, height, size=28, color=text, bold=false) {
    const q = s.shapes.add({ geometry:'textbox', position:{left,top,width,height}, fill:'none', line:{fill:'none',width:0} });
    q.text = value;
    q.text.style = { fontFamily:'Aptos',fontSize:size,color,bold };
    return q;
  }
  for (let i=start;i<end;i++) {
    const d=slides[i];
    const s=presentation.slides.add({width:1280,height:720});
    if(i===0) {
      s.background.fill='#0B2220';
      box(s,'Akıllı Geri Dönüşüm\nve Otomatik Atık Ayırma',86,160,1080,190,58,'#FFFFFF',true);
      box(s,'BTU Projesi\nGörüntü sınıflandırma, ESP32 kontrolü ve MSSQL kayıt sistemi',90,400,1050,120,29,'#9BE0BD');
      s.speakerNotes.text=d.notes;
      continue;
    }
    s.background.fill='#F6F8F3';
    box(s,d.title,70,45,1140,92,43,ink,true);
    box(s,String(i+1).padStart(2,'0'),1140,663,70,30,19,muted);
    if(d.kind==='steps') {
      d.rows.forEach((r,j)=>{
        const y=153+j*92;
        box(s,r[0],73,y,52,49,37,accent,true);
        box(s,r[1],146,y,1030,43,30,ink,true);
        box(s,r[2],146,y+42,1030,42,25,muted);
      });
    } else if(d.kind==='table') {
      const bottom=d.foot?573:610;
      const t=s.tables.add({rows:d.rows.length+1,columns:2,left:73,top:155,width:1134,height:bottom-155,columnWidths:[450,684],values:[d.headers,...d.rows]});
      t.borders.assign({fill:'#D5E1D6',width:0.6,style:'solid'});
      for(let r=0;r<d.rows.length+1;r++)for(let c=0;c<2;c++){
        const cell=t.getCell(r,c); cell.fill=r===0?ink:(r%2?'#FFFFFF':'#EDF3EC');
        cell.text.style={fontFamily:'Aptos',fontSize:24,color:r===0?'#FFFFFF':text,bold:r===0};
      }
      if(d.foot)box(s,d.foot,75,601,1120,55,22,muted);
    } else if(d.kind==='data'||d.kind==='metrics') {
      if(d.lead)box(s,d.lead,75,150,1130,67,30,ink,true);
      const y=d.lead?248:190;
      d.stats.forEach((r,j)=>{
        box(s,r[0],76+j*380,y,355,90,64,accent,true);
        box(s,r[1],78+j*380,y+92,350,50,26,muted);
      });
      box(s,d.body,78,y+182,1120,210,29,text);
    } else {
      if(d.lead)box(s,d.lead,75,150,1130,72,30,ink,true);
      const y=d.lead?260:175;
      box(s,d.leftTitle,75,y,535,55,31,accent,true);
      box(s,d.rightTitle,668,y,535,55,31,accent,true);
      box(s,d.left,75,y+75,535,260,28,text);
      box(s,d.right,668,y+75,535,260,28,text);
      if(d.foot)box(s,d.foot,75,612,1120,49,23,muted);
    }
    s.speakerNotes.text=d.notes;
  }
  return {slideCount:presentation.slides.items.length};
}
