setInterval(() => {
  const box = document.getElementById("alerts");
  if (!box) return;   // ✅ safety check

  const div = document.createElement("div");
  div.className = "alert";
  div.innerText = "Suspicious behaviour detected @ " + new Date().toLocaleTimeString();
  box.prepend(div);

  if (box.children.length > 20) box.lastChild.remove();
}, 3000);
