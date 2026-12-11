import http from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import path from 'node:path';
const root = process.cwd();
const types = {'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.svg':'image/svg+xml'};
http.createServer(async (req,res)=>{ let p=decodeURIComponent(new URL(req.url,'http://localhost').pathname); if(p==='/') p='/index.html'; const file=path.resolve(root,'.'+p); if(!file.startsWith(root)){res.writeHead(403);return res.end('Forbidden')} try {await stat(file); const body=await readFile(file);res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream'});res.end(body)}catch{res.writeHead(404);res.end('Not found')} }).listen(process.env.PORT||4173,()=>console.log(`GanaKosha running at http://localhost:${process.env.PORT||4173}`));
