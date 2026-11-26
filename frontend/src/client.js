import Ajv from 'ajv/dist/2020.js'; import addFormats from 'ajv-formats'; import {schemas} from './schemas.js';
const ajv=new Ajv({strict:false}); addFormats(ajv); let access=null; let refreshing=null; const validators=new Map();
export function validate(name,data){if(!name)return data;if(!validators.has(name))validators.set(name,ajv.compile({...schemas[name],definitions:schemas}));if(!validators.get(name)(data))throw new Error('Ответ сервера не соответствует контракту');return data;}
export function store(t){access=t.access_token;sessionStorage.setItem('refresh',t.refresh_token);}
export function logout(){access=null;sessionStorage.removeItem('refresh');}
async function refresh(){if(!refreshing)refreshing=request('/v1/auth/refresh',{method:'POST',body:{refresh_token:sessionStorage.getItem('refresh')},schema:'Tokens',auth:false}).then(store).finally(()=>{refreshing=null});return refreshing;}
export async function request(path,{method='GET',body,schema,auth=true,retried=false,key}={}){const controller=new AbortController(); const timer=setTimeout(()=>controller.abort(),10000);let r;
try{r=await fetch('/api'+path,{method,headers:{'Content-Type':'application/json',...(auth&&access?{Authorization:'Bearer '+access}:{}),...(key?{'Idempotency-Key':key}:{})},body:body?JSON.stringify(body):undefined,signal:controller.signal});}catch{throw new Error('Сеть недоступна. Повторите запрос.');}finally{clearTimeout(timer);}
if(r.status===401&&auth&&!retried&&sessionStorage.getItem('refresh')){await refresh();return request(path,{method,body,schema,auth,retried:true,key});}
const data=await r.json().catch(()=>null);if(!r.ok)throw new Error(({'urn:gatelog:forbidden':'Недостаточно прав','urn:gatelog:invalid_credentials':'Неверный логин или пароль','urn:gatelog:duplicate_code':'Такой код уже существует'}[data?.type]||data?.title||'Сервис недоступен')+(data?.request_id?' (код '+data.request_id+')':''));return validate(schema,data);}
