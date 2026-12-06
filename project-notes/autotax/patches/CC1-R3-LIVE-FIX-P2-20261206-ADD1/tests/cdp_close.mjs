// Close specific CDP targets by id prefix (only tabs this tool opened). usage: node cdp_close.mjs <wsUrl> <idPrefix>...
const [ws_url,...ids]=process.argv.slice(2);const ws=new WebSocket(ws_url);let n=0;
ws.onopen=()=>ws.send(JSON.stringify({id:++n,method:'Target.getTargets'}));
ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id===1){for(const t of m.result.targetInfos.filter(t=>ids.some(i=>t.targetId.startsWith(i))))
 {console.log('close',t.targetId.slice(0,8));ws.send(JSON.stringify({id:++n,method:'Target.closeTarget',params:{targetId:t.targetId}}))}}};
setTimeout(()=>process.exit(0),3000);
