async function enter(user){me=user;await refresh();$('identity').textContent=user.username+' | '+user.role;$('signin').hidden=true;$('workspace').hidden=false;switchModule(module)}
$('loginform').onsubmit=async e=>{e.preventDefault();const f=e.target.elements;try{await enter(await api('login',{username:f.username.value,password:f.password.value}));e.target.reset()}catch(err){$('loginerror').textContent=err.message}};
$('refresh').onclick=async()=>{try{await refresh()}catch(e){alert(e.message)}};
$('logout').onclick=async()=>{try{await api('logout',{});location.reload()}catch(e){alert(e.message)}};
api('me').then(enter).catch(()=>{});
