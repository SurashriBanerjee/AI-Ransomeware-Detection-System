async function getData(){
try{
const r=await fetch("http://127.0.0.1:5000/data");
return await r.json();
}catch{
return {risk:Math.floor(Math.random()*100),modified:Math.random()*20,renamed:Math.random()*10,proc:Math.random()*4};
}
}