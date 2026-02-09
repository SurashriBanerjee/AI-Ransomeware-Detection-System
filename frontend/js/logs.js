const table=document.getElementById("logTable");
setInterval(()=>{
const row=document.createElement("tr");
row.innerHTML=`<td>${new Date().toLocaleTimeString()}</td><td>notes.txt</td><td>modify</td>`;
table.prepend(row);
},1500);