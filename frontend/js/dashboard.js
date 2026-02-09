const circle=document.getElementById("riskCircle");
const text=document.getElementById("riskText");
const score=document.getElementById("riskScore");
let labels=[],data=[];


const chart=new Chart(document.getElementById("activityChart"),{
type:"line",
data:{labels,datasets:[{data,borderColor:"#2bdcff",fill:true,backgroundColor:"rgba(43,220,255,0.15)",pointRadius:0}]},
options:{animation:false,plugins:{legend:{display:false}},scales:{x:{display:false},y:{beginAtZero:true}}}
});


function level(r){
if(r<40)return["SAFE","safe"];
if(r<75)return["SUSPICIOUS","suspicious"];
return["UNDER ATTACK","attack"];
}


async function update(){
const d=await getData();
score.innerText=d.risk;
const [label,cls]=level(d.risk);
text.innerText=label;
circle.className=cls;


const activity=d.modified+d.renamed+(d.proc*3);
labels.push("");data.push(activity);
if(labels.length>30){labels.shift();data.shift();}
chart.update();
}
setInterval(update,1000);