// serves this folder; /ad/ and /k3/ point at the shared mascot folders
const http=require('http'),fs=require('fs'),path=require('path');const TH=process.env.THREE_DIR||'/tmp/claude-0/s/186562664521/scratchpad/three/node_modules/three';
exports.serve=port=>http.createServer((q,a)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u.startsWith('/three/')?TH+u.slice(6):u.startsWith('/fonts/')?require('os').homedir()+'/.fonts'+u.slice(6):u.startsWith('/k3/')?path.join(__dirname,'../kcs-3d',u.slice(4)):u.startsWith('/ks/')?path.join(__dirname,'../kcs-series',u.slice(4)):u.startsWith('/ad/')?path.join(__dirname,'../kcs-ad',u.slice(4)):path.join(__dirname,u);
 fs.readFile(f,(e,b)=>{if(e){a.statusCode=404;return a.end()}a.setHeader('content-type',{'.js':'text/javascript','.html':'text/html; charset=utf-8','.json':'application/json'}[path.extname(f)]||'application/octet-stream');a.end(b)})}).listen(port);
exports.args=require('../kcs-ad/srv.js').args;
