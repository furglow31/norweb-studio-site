// Puente: la app usa claude.use('db'|'user'|'downloads'|'desktop').
// Aquí se cumple con Firebase (login de Google + Firestore). Solo entran las cuentas autorizadas (Norlan y Engel).
(function(){
  const V='10.14.1', B='https://www.gstatic.com/firebasejs/'+V+'/';
  const OWNER='norlanp934@gmail.com'; const ALLOWED=[OWNER,'engeltoruno3@gmail.com'];
  const cfg={apiKey:"AIzaSyAPcdZUJ3rFXOEWZdssEZ9nPWMyhcEYC6s",authDomain:"agencia-nicaragua.firebaseapp.com",projectId:"agencia-nicaragua",storageBucket:"agencia-nicaragua.firebasestorage.app",messagingSenderId:"350420139088",appId:"1:350420139088:web:ce7e23166c0b0f13842555"};
  let resolveDb; const dbReady=new Promise(r=>resolveDb=r);
  let canEdit=false;
  const gate=()=>document.getElementById('gate');
  function showGate(msg,btn){const g=gate();if(!g)return;g.classList.remove('hide');g.querySelector('[data-msg]').textContent=msg;g.querySelector('[data-login]').classList.toggle('hide',!btn)}
  async function boot(){
    try{
      const [{initializeApp},A,F]=await Promise.all([import(B+'firebase-app.js'),import(B+'firebase-auth.js'),import(B+'firebase-firestore.js')]);
      const app=initializeApp(cfg);
      const auth=A.getAuth(app); auth.languageCode='es';
      let fs; try{fs=F.initializeFirestore(app,{localCache:F.persistentLocalCache({tabManager:F.persistentMultipleTabManager()})})}catch(e){fs=F.getFirestore(app)}
      const prov=new A.GoogleAuthProvider(); prov.setCustomParameters({prompt:'select_account'});
      document.addEventListener('click',async e=>{
        if(e.target.closest('[data-login]')){try{await A.signInWithPopup(auth,prov)}catch(err){if(/popup-blocked|operation-not-supported|cancelled-popup/.test(err&&err.code||''))await A.signInWithRedirect(auth,prov);else showGate('No se pudo entrar: '+(err&&err.code||'error'),true)}}
        if(e.target.closest('[data-logout]')){await A.signOut(auth);location.reload()}
      });
      try{await A.getRedirectResult(auth)}catch(e){}
      let started=false;
      A.onAuthStateChanged(auth,u=>{
        if(!u){showGate('Entra con tu cuenta de Google para ver la agencia.',true);return}
        if(!ALLOWED.includes((u.email||'').toLowerCase())||!u.emailVerified){showGate('Esta cuenta ('+u.email+') no tiene acceso. Solo entran las cuentas autorizadas (Norlan y Engel).',false);const g=gate();g&&g.querySelector('[data-logout]').classList.remove('hide');return}
        canEdit=true; gate()&&gate().classList.add('hide'); const lo=document.getElementById('logoutBtn'); if(lo)lo.classList.remove('hide');
        if(started)return; started=true;
        resolveDb({
          collection:c=>({onSnapshot:(ok,ko)=>F.onSnapshot(F.collection(fs,c),s=>ok({docs:s.docs.map(d=>({id:d.id,data:()=>d.data()}))}),ko)}),
          doc:p=>{const [c,id]=p.split('/');const r=F.doc(fs,c,id);return{set:d=>F.setDoc(r,d),merge:d=>F.setDoc(r,d,{merge:true}),delete:()=>F.deleteDoc(r)}},
          token:()=>auth.currentUser?auth.currentUser.getIdToken():Promise.reject(new Error('sin sesión'))
        });
      });
    }catch(e){showGate('No se pudo cargar. Revisa tu internet y vuelve a abrir la app.',false)}
  }
  const downloads={save:async({filename,data})=>{const u=URL.createObjectURL(data);const a=document.createElement('a');a.href=u;a.download=filename;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);return{status:'saved'}}};
  window.claude={use:async k=>k==='db'?dbReady:k==='user'?{canEdit:async()=>{await dbReady;return canEdit}}:k==='downloads'?downloads:null};
  boot();
  // instalar como app
  let deferred=null;
  window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();deferred=e;const b=document.getElementById('inst');if(b){b.classList.remove('hide');b.onclick=async()=>{b.classList.add('hide');deferred.prompt();deferred=null}}});
  if('serviceWorker' in navigator)window.addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
})();
