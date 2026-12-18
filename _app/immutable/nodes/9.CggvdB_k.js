import{s as br,d as n,C as Be,D as cr,b as m,i as l,a as $,E as xt,c as p,h as kr,e as w,f as Mt,r as F,t as se,g as M,j as d,k as g,u as oe,l as pr,m as Tr,o as Er,n as Cr,p as xr,q as Le}from"../chunks/scheduler.OotNF957.js";import{S as Mr,i as Hr,d as H,t as E,a as b,c as Pt,m as z,b as L,e as R,g as Ot}from"../chunks/index.Bn6xtZNo.js";import{D as dr,e as zr,s as Lr,Q as Nt,p as Rr,C as K,a as wr,r as gr,b as Ar}from"../chunks/VennDiagram.svelte_svelte_type_style_lang.FNA7LKLh.js";import{w as qr}from"../chunks/entry.Cwy42672.js";import{h as Je}from"../chunks/setTrackProxy.Cyfckp0w.js";import{p as Ir}from"../chunks/stores.D735l2dZ.js";import{G as Dr,Q as Ft,B as St}from"../chunks/BigValue.Cxd2al0E.js";import{p as Pr}from"../chunks/profile.BW8tN6E9.js";function Or(c){let a,_=v.title+"",r;return{c(){a=g("h1"),r=oe(_),this.h()},l(u){a=w(u,"H1",{class:!0});var f=F(a);r=se(f,_),f.forEach(n),this.h()},h(){m(a,"class","title")},m(u,f){l(u,a,f),$(a,r)},p:Le,d(u){u&&n(a)}}}function Nr(c){return{c(){this.h()},l(a){this.h()},h(){document.title="Evidence"},m:Le,p:Le,d:Le}}function Sr(c){let a,_,r,u,f;return document.title=a=v.title,{c(){_=d(),r=g("meta"),u=d(),f=g("meta"),this.h()},l(s){_=p(s),r=w(s,"META",{property:!0,content:!0}),u=p(s),f=w(s,"META",{name:!0,content:!0}),this.h()},h(){var s,t;m(r,"property","og:title"),m(r,"content",((s=v.og)==null?void 0:s.title)??v.title),m(f,"name","twitter:title"),m(f,"content",((t=v.og)==null?void 0:t.title)??v.title)},m(s,t){l(s,_,t),l(s,r,t),l(s,u,t),l(s,f,t)},p(s,t){t&0&&a!==(a=v.title)&&(document.title=a)},d(s){s&&(n(_),n(r),n(u),n(f))}}}function Fr(c){var f,s;let a,_,r=(v.description||((f=v.og)==null?void 0:f.description))&&jr(),u=((s=v.og)==null?void 0:s.image)&&Vr();return{c(){r&&r.c(),a=d(),u&&u.c(),_=Mt()},l(t){r&&r.l(t),a=p(t),u&&u.l(t),_=Mt()},m(t,h){r&&r.m(t,h),l(t,a,h),u&&u.m(t,h),l(t,_,h)},p(t,h){var C,O;(v.description||(C=v.og)!=null&&C.description)&&r.p(t,h),(O=v.og)!=null&&O.image&&u.p(t,h)},d(t){t&&(n(a),n(_)),r&&r.d(t),u&&u.d(t)}}}function jr(c){let a,_,r,u,f;return{c(){a=g("meta"),_=d(),r=g("meta"),u=d(),f=g("meta"),this.h()},l(s){a=w(s,"META",{name:!0,content:!0}),_=p(s),r=w(s,"META",{property:!0,content:!0}),u=p(s),f=w(s,"META",{name:!0,content:!0}),this.h()},h(){var s,t,h;m(a,"name","description"),m(a,"content",v.description??((s=v.og)==null?void 0:s.description)),m(r,"property","og:description"),m(r,"content",((t=v.og)==null?void 0:t.description)??v.description),m(f,"name","twitter:description"),m(f,"content",((h=v.og)==null?void 0:h.description)??v.description)},m(s,t){l(s,a,t),l(s,_,t),l(s,r,t),l(s,u,t),l(s,f,t)},p:Le,d(s){s&&(n(a),n(_),n(r),n(u),n(f))}}}function Vr(c){let a,_,r;return{c(){a=g("meta"),_=d(),r=g("meta"),this.h()},l(u){a=w(u,"META",{property:!0,content:!0}),_=p(u),r=w(u,"META",{name:!0,content:!0}),this.h()},h(){var u,f;m(a,"property","og:image"),m(a,"content",wr((u=v.og)==null?void 0:u.image)),m(r,"name","twitter:image"),m(r,"content",wr((f=v.og)==null?void 0:f.image))},m(u,f){l(u,a,f),l(u,_,f),l(u,r,f)},p:Le,d(u){u&&(n(a),n(_),n(r))}}}function hr(c){let a,_;return a=new Ft({props:{queryID:"owner",queryResult:c[1]}}),{c(){R(a.$$.fragment)},l(r){L(a.$$.fragment,r)},m(r,u){z(a,r,u),_=!0},p(r,u){const f={};u&2&&(f.queryResult=r[1]),a.$set(f)},i(r){_||(b(a.$$.fragment,r),_=!0)},o(r){E(a.$$.fragment,r),_=!1},d(r){H(a,r)}}}function Br(c){let a,_,r,u,f,s;return a=new St({props:{data:c[1],value:"n_provider_orgs",title:"Provider organizations",fmt:"#,##0"}}),r=new St({props:{data:c[1],value:"n_hospitals",title:"Hospitals",fmt:"#,##0"}}),f=new St({props:{data:c[1],value:"n_joint_ventures",title:"Joint ventures",fmt:"#,##0"}}),{c(){R(a.$$.fragment),_=d(),R(r.$$.fragment),u=d(),R(f.$$.fragment)},l(t){L(a.$$.fragment,t),_=p(t),L(r.$$.fragment,t),u=p(t),L(f.$$.fragment,t)},m(t,h){z(a,t,h),l(t,_,h),z(r,t,h),l(t,u,h),z(f,t,h),s=!0},p(t,h){const C={};h&2&&(C.data=t[1]),a.$set(C);const O={};h&2&&(O.data=t[1]),r.$set(O);const A={};h&2&&(A.data=t[1]),f.$set(A)},i(t){s||(b(a.$$.fragment,t),b(r.$$.fragment,t),b(f.$$.fragment,t),s=!0)},o(t){E(a.$$.fragment,t),E(r.$$.fragment,t),E(f.$$.fragment,t),s=!1},d(t){t&&(n(_),n(u)),H(a,t),H(r,t),H(f,t)}}}function $r(c){let a,_;return a=new Ft({props:{queryID:"organizations",queryResult:c[2]}}),{c(){R(a.$$.fragment)},l(r){L(a.$$.fragment,r)},m(r,u){z(a,r,u),_=!0},p(r,u){const f={};u&4&&(f.queryResult=r[2]),a.$set(f)},i(r){_||(b(a.$$.fragment,r),_=!0)},o(r){E(a.$$.fragment,r),_=!1},d(r){H(a,r)}}}function Jr(c){let a,_,r,u,f,s,t,h,C,O,A,T,q,x,N,j,S,Q;return a=new K({props:{id:"org_name",title:"Provider organization",wrap:"true"}}),r=new K({props:{id:"org_type_structure",title:"Structure"}}),f=new K({props:{id:"profit_status",title:"Status"}}),t=new K({props:{id:"n_ccns",title:"Hospitals",fmt:"#,##0"}}),C=new K({props:{id:"effective_pct",title:"Effective %",fmt:"0.0"}}),A=new K({props:{id:"pct_basis",title:"Basis",align:"center"}}),q=new K({props:{id:"ownership_depth",title:"Depth",align:"center"}}),N=new K({props:{id:"is_JV",title:"JV?",align:"center"}}),S=new K({props:{id:"n_ultimate_owners",title:"Owners",align:"center"}}),{c(){R(a.$$.fragment),_=d(),R(r.$$.fragment),u=d(),R(f.$$.fragment),s=d(),R(t.$$.fragment),h=d(),R(C.$$.fragment),O=d(),R(A.$$.fragment),T=d(),R(q.$$.fragment),x=d(),R(N.$$.fragment),j=d(),R(S.$$.fragment)},l(o){L(a.$$.fragment,o),_=p(o),L(r.$$.fragment,o),u=p(o),L(f.$$.fragment,o),s=p(o),L(t.$$.fragment,o),h=p(o),L(C.$$.fragment,o),O=p(o),L(A.$$.fragment,o),T=p(o),L(q.$$.fragment,o),x=p(o),L(N.$$.fragment,o),j=p(o),L(S.$$.fragment,o)},m(o,y){z(a,o,y),l(o,_,y),z(r,o,y),l(o,u,y),z(f,o,y),l(o,s,y),z(t,o,y),l(o,h,y),z(C,o,y),l(o,O,y),z(A,o,y),l(o,T,y),z(q,o,y),l(o,x,y),z(N,o,y),l(o,j,y),z(S,o,y),Q=!0},p:Le,i(o){Q||(b(a.$$.fragment,o),b(r.$$.fragment,o),b(f.$$.fragment,o),b(t.$$.fragment,o),b(C.$$.fragment,o),b(A.$$.fragment,o),b(q.$$.fragment,o),b(N.$$.fragment,o),b(S.$$.fragment,o),Q=!0)},o(o){E(a.$$.fragment,o),E(r.$$.fragment,o),E(f.$$.fragment,o),E(t.$$.fragment,o),E(C.$$.fragment,o),E(A.$$.fragment,o),E(q.$$.fragment,o),E(N.$$.fragment,o),E(S.$$.fragment,o),Q=!1},d(o){o&&(n(_),n(u),n(s),n(h),n(O),n(T),n(x),n(j)),H(a,o),H(r,o),H(f,o),H(t,o),H(C,o),H(A,o),H(q,o),H(N,o),H(S,o)}}}function vr(c){let a,_;return a=new Ft({props:{queryID:"mix",queryResult:c[3]}}),{c(){R(a.$$.fragment)},l(r){L(a.$$.fragment,r)},m(r,u){z(a,r,u),_=!0},p(r,u){const f={};u&8&&(f.queryResult=r[3]),a.$set(f)},i(r){_||(b(a.$$.fragment,r),_=!0)},o(r){E(a.$$.fragment,r),_=!1},d(r){H(a,r)}}}function Qr(c){let a,_,r,u,f,s;return a=new K({props:{id:"structure",title:"Structure"}}),r=new K({props:{id:"organizations",title:"Organizations",fmt:"#,##0"}}),f=new K({props:{id:"hospitals",title:"Hospitals",fmt:"#,##0"}}),{c(){R(a.$$.fragment),_=d(),R(r.$$.fragment),u=d(),R(f.$$.fragment)},l(t){L(a.$$.fragment,t),_=p(t),L(r.$$.fragment,t),u=p(t),L(f.$$.fragment,t)},m(t,h){z(a,t,h),l(t,_,h),z(r,t,h),l(t,u,h),z(f,t,h),s=!0},p:Le,i(t){s||(b(a.$$.fragment,t),b(r.$$.fragment,t),b(f.$$.fragment,t),s=!0)},o(t){E(a.$$.fragment,t),E(r.$$.fragment,t),E(f.$$.fragment,t),s=!1},d(t){t&&(n(_),n(u)),H(a,t),H(r,t),H(f,t)}}}function Ur(c){let a,_,r,u,f,s,t,h,C=c[1][0].ultimate_owner_name+"",O,A,T,q,x,N,j,S=(c[1][0].owner_state??"an unreported state")+"",Q,o,y,V,Oe='<a href="#ownership-diagram">Ownership diagram</a>',le,U,Y=`Everything this owner controls, as a single picture. The owner sits at the
centre or top; <strong class="markdown">grey</strong> boxes are intermediate holding companies, <strong class="markdown">pale
blue</strong> boxes are provider organizations labelled with their hospital counts.`,G,B,Ne=`Edges are labelled with the ownership percentage CMS filed. A <strong class="markdown">dashed</strong> edge
means no percentage was filed — the diagram never shows a number that does
not exist in the source.`,_e,J,k,Se,We,et,Re,jt=`Click the diagram to open it full size in a new tab. It is a vector
image, so it stays sharp at any zoom.`,tt,W,Vt='<a href="#organizations-owned">Organizations owned</a>',rt,me,Bt=`Every provider organization that resolves up to this owner. A joint venture
appears here <em class="markdown">and</em> under its other owners.`,nt,ue,Jt=`<strong class="markdown">Effective %</strong> is the ownership share carried along the chain — the product
of the percentages at each step. It is blank wherever it could not be
computed honestly; see the confidence column.`,at,Fe,fe,it,ee,Qt='<a href="#how-to-read-basis">How to read &quot;Basis&quot;</a>',st,ce,Ut='<thead class="markdown"><tr class="markdown"><th align="left" class="markdown">Value</th> <th align="left" class="markdown">Meaning</th></tr></thead> <tbody class="markdown"><tr class="markdown"><td align="left" class="markdown"><strong class="markdown">Exact</strong></td> <td align="left" class="markdown">Every step in the chain carried a filed percentage</td></tr> <tr class="markdown"><td align="left" class="markdown"><strong class="markdown">Rescaled</strong></td> <td align="left" class="markdown">Some organization&#39;s shares summed above 100%, so they were rescaled to be arithmetically coherent. The result is an estimate</td></tr> <tr class="markdown"><td align="left" class="markdown"><strong class="markdown">Incomplete</strong></td> <td align="left" class="markdown">At least one route had no percentage, so any total would be a lower bound only</td></tr> <tr class="markdown"><td align="left" class="markdown"><strong class="markdown">Not filed</strong></td> <td align="left" class="markdown">No usable percentage anywhere in the chain</td></tr></tbody>',ot,pe,Gt='Only <strong class="markdown">Exact</strong> rows should be read as the figure CMS actually filed.',lt,te,Xt='<a href="#organization-mix">Organization mix</a>',_t,de,Zt=`How this owner's provider organizations break down by legal structure, as
recorded in PECOS. "OTHER" is CMS's own catch-all value.`,mt,je,we,ut,re,Kt='<a href="#owner-classification">Owner classification</a>',ft,ge,Yt="As flagged by CMS in the All Owners file.",ct,ne,Ae,Wt='<tr class="markdown"><th align="left" class="markdown">Flag</th> <th align="left" class="markdown">Value</th></tr>',Ht,X,he,$e,er="Private equity",zt,qe,Qe=(c[1][0].is_private_equity??"—")+"",pt,Lt,ve,ye,tr="REIT",Rt,Ie,Ue=(c[1][0].is_reit??"—")+"",dt,At,be,ke,rr="Holding company",qt,De,Ge=(c[1][0].is_holding_company??"—")+"",wt,It,Te,Ee,nr="Chain home office",Dt,Pe,Xe=(c[1][0].is_chain_home_office??"—")+"",gt,ht,Ce,ar='PECOS owner ID <code class="markdown">{owner[0].ultimate_owner_id}</code>.',$t,Ze,vt,xe,ir='<a href="/pecos_puf_ownership_modeling_experiment/" class="markdown">← All owners</a> · <a href="/pecos_puf_ownership_modeling_experiment/caveats" class="markdown">Caveats</a>',yt,Me,sr=`<p class="markdown">⚠️ Owner records are only partly de-duplicated, so a corporate family may
still appear more than once. See <strong class="markdown"><a href="/pecos_puf_ownership_modeling_experiment/caveats" class="markdown">caveats</a></strong>.</p>`,Z,ae=typeof v<"u"&&v.title&&v.hide_title!==!0&&Or();function yr(e,i){return typeof v<"u"&&v.title?Sr:Nr}let Ke=yr()(c),ie=typeof v=="object"&&Fr(),I=c[1]&&hr(c);T=new Dr({props:{cols:"3",$$slots:{default:[Br]},$$scope:{ctx:c}}});let D=c[2]&&$r(c);fe=new dr({props:{data:c[2],search:"true",rows:"25",$$slots:{default:[Jr]},$$scope:{ctx:c}}});let P=c[3]&&vr(c);return we=new dr({props:{data:c[3],rows:"10",$$slots:{default:[Qr]},$$scope:{ctx:c}}}),{c(){ae&&ae.c(),a=d(),Ke.c(),_=g("meta"),r=g("meta"),ie&&ie.c(),u=Mt(),f=d(),I&&I.c(),s=d(),t=g("h1"),h=g("a"),O=oe(C),A=d(),R(T.$$.fragment),q=d(),x=g("p"),N=oe("Registered in "),j=g("strong"),Q=oe(S),o=oe("."),y=d(),V=g("h2"),V.innerHTML=Oe,le=d(),U=g("p"),U.innerHTML=Y,G=d(),B=g("p"),B.innerHTML=Ne,_e=d(),J=g("a"),k=g("img"),et=d(),Re=g("small"),Re.textContent=jt,tt=d(),W=g("h2"),W.innerHTML=Vt,rt=d(),me=g("p"),me.innerHTML=Bt,nt=d(),ue=g("p"),ue.innerHTML=Jt,at=d(),D&&D.c(),Fe=d(),R(fe.$$.fragment),it=d(),ee=g("h3"),ee.innerHTML=Qt,st=d(),ce=g("table"),ce.innerHTML=Ut,ot=d(),pe=g("p"),pe.innerHTML=Gt,lt=d(),te=g("h2"),te.innerHTML=Xt,_t=d(),de=g("p"),de.textContent=Zt,mt=d(),P&&P.c(),je=d(),R(we.$$.fragment),ut=d(),re=g("h2"),re.innerHTML=Kt,ft=d(),ge=g("p"),ge.textContent=Yt,ct=d(),ne=g("table"),Ae=g("thead"),Ae.innerHTML=Wt,Ht=d(),X=g("tbody"),he=g("tr"),$e=g("td"),$e.textContent=er,zt=d(),qe=g("td"),pt=oe(Qe),Lt=d(),ve=g("tr"),ye=g("td"),ye.textContent=tr,Rt=d(),Ie=g("td"),dt=oe(Ue),At=d(),be=g("tr"),ke=g("td"),ke.textContent=rr,qt=d(),De=g("td"),wt=oe(Ge),It=d(),Te=g("tr"),Ee=g("td"),Ee.textContent=nr,Dt=d(),Pe=g("td"),gt=oe(Xe),ht=d(),Ce=g("p"),Ce.innerHTML=ar,$t=d(),Ze=g("hr"),vt=d(),xe=g("p"),xe.innerHTML=ir,yt=d(),Me=g("blockquote"),Me.innerHTML=sr,this.h()},l(e){ae&&ae.l(e),a=p(e);const i=kr("svelte-2igo1p",document.head);Ke.l(i),_=w(i,"META",{name:!0,content:!0}),r=w(i,"META",{name:!0,content:!0}),ie&&ie.l(i),u=Mt(),i.forEach(n),f=p(e),I&&I.l(e),s=p(e),t=w(e,"H1",{class:!0,id:!0});var Ye=F(t);h=w(Ye,"A",{href:!0});var Ve=F(h);O=se(Ve,C),Ve.forEach(n),Ye.forEach(n),A=p(e),L(T.$$.fragment,e),q=p(e),x=w(e,"P",{class:!0});var He=F(x);N=se(He,"Registered in "),j=w(He,"STRONG",{class:!0});var or=F(j);Q=se(or,S),or.forEach(n),o=se(He,"."),He.forEach(n),y=p(e),V=w(e,"H2",{class:!0,id:!0,"data-svelte-h":!0}),M(V)!=="svelte-9qsdha"&&(V.innerHTML=Oe),le=p(e),U=w(e,"P",{class:!0,"data-svelte-h":!0}),M(U)!=="svelte-768f9q"&&(U.innerHTML=Y),G=p(e),B=w(e,"P",{class:!0,"data-svelte-h":!0}),M(B)!=="svelte-z83szn"&&(B.innerHTML=Ne),_e=p(e),J=w(e,"A",{href:!0,target:!0,rel:!0});var lr=F(J);k=w(lr,"IMG",{src:!0,alt:!0,style:!0}),lr.forEach(n),et=p(e),Re=w(e,"SMALL",{"data-svelte-h":!0}),M(Re)!=="svelte-dui3e2"&&(Re.textContent=jt),tt=p(e),W=w(e,"H2",{class:!0,id:!0,"data-svelte-h":!0}),M(W)!=="svelte-dmyqnx"&&(W.innerHTML=Vt),rt=p(e),me=w(e,"P",{class:!0,"data-svelte-h":!0}),M(me)!=="svelte-i5ctpe"&&(me.innerHTML=Bt),nt=p(e),ue=w(e,"P",{class:!0,"data-svelte-h":!0}),M(ue)!=="svelte-nila5d"&&(ue.innerHTML=Jt),at=p(e),D&&D.l(e),Fe=p(e),L(fe.$$.fragment,e),it=p(e),ee=w(e,"H3",{class:!0,id:!0,"data-svelte-h":!0}),M(ee)!=="svelte-q7e13x"&&(ee.innerHTML=Qt),st=p(e),ce=w(e,"TABLE",{class:!0,"data-svelte-h":!0}),M(ce)!=="svelte-15sq5mh"&&(ce.innerHTML=Ut),ot=p(e),pe=w(e,"P",{class:!0,"data-svelte-h":!0}),M(pe)!=="svelte-m1syca"&&(pe.innerHTML=Gt),lt=p(e),te=w(e,"H2",{class:!0,id:!0,"data-svelte-h":!0}),M(te)!=="svelte-pxwmij"&&(te.innerHTML=Xt),_t=p(e),de=w(e,"P",{class:!0,"data-svelte-h":!0}),M(de)!=="svelte-1jkqds"&&(de.textContent=Zt),mt=p(e),P&&P.l(e),je=p(e),L(we.$$.fragment,e),ut=p(e),re=w(e,"H2",{class:!0,id:!0,"data-svelte-h":!0}),M(re)!=="svelte-1rf9krr"&&(re.innerHTML=Kt),ft=p(e),ge=w(e,"P",{class:!0,"data-svelte-h":!0}),M(ge)!=="svelte-adi56p"&&(ge.textContent=Yt),ct=p(e),ne=w(e,"TABLE",{class:!0});var bt=F(ne);Ae=w(bt,"THEAD",{class:!0,"data-svelte-h":!0}),M(Ae)!=="svelte-192av5u"&&(Ae.innerHTML=Wt),Ht=p(bt),X=w(bt,"TBODY",{class:!0});var ze=F(X);he=w(ze,"TR",{class:!0});var kt=F(he);$e=w(kt,"TD",{align:!0,class:!0,"data-svelte-h":!0}),M($e)!=="svelte-twsei7"&&($e.textContent=er),zt=p(kt),qe=w(kt,"TD",{align:!0,class:!0});var _r=F(qe);pt=se(_r,Qe),_r.forEach(n),kt.forEach(n),Lt=p(ze),ve=w(ze,"TR",{class:!0});var Tt=F(ve);ye=w(Tt,"TD",{align:!0,class:!0,"data-svelte-h":!0}),M(ye)!=="svelte-udfb1l"&&(ye.textContent=tr),Rt=p(Tt),Ie=w(Tt,"TD",{align:!0,class:!0});var mr=F(Ie);dt=se(mr,Ue),mr.forEach(n),Tt.forEach(n),At=p(ze),be=w(ze,"TR",{class:!0});var Et=F(be);ke=w(Et,"TD",{align:!0,class:!0,"data-svelte-h":!0}),M(ke)!=="svelte-1gb5u4x"&&(ke.textContent=rr),qt=p(Et),De=w(Et,"TD",{align:!0,class:!0});var ur=F(De);wt=se(ur,Ge),ur.forEach(n),Et.forEach(n),It=p(ze),Te=w(ze,"TR",{class:!0});var Ct=F(Te);Ee=w(Ct,"TD",{align:!0,class:!0,"data-svelte-h":!0}),M(Ee)!=="svelte-f7ap3h"&&(Ee.textContent=nr),Dt=p(Ct),Pe=w(Ct,"TD",{align:!0,class:!0});var fr=F(Pe);gt=se(fr,Xe),fr.forEach(n),Ct.forEach(n),ze.forEach(n),bt.forEach(n),ht=p(e),Ce=w(e,"P",{class:!0,"data-svelte-h":!0}),M(Ce)!=="svelte-ilz30f"&&(Ce.innerHTML=ar),$t=p(e),Ze=w(e,"HR",{class:!0}),vt=p(e),xe=w(e,"P",{class:!0,"data-svelte-h":!0}),M(xe)!=="svelte-72svcw"&&(xe.innerHTML=ir),yt=p(e),Me=w(e,"BLOCKQUOTE",{class:!0,"data-svelte-h":!0}),M(Me)!=="svelte-5w0jlm"&&(Me.innerHTML=sr),this.h()},h(){m(_,"name","twitter:card"),m(_,"content","summary_large_image"),m(r,"name","twitter:site"),m(r,"content","@evidence_dev"),m(h,"href","#owner0ultimate_owner_name"),m(t,"class","markdown"),m(t,"id","owner0ultimate_owner_name"),m(j,"class","markdown"),m(x,"class","markdown"),m(V,"class","markdown"),m(V,"id","ownership-diagram"),m(U,"class","markdown"),m(B,"class","markdown"),cr(k.src,Se=`/pecos_puf_ownership_modeling_experiment/graphs/${c[0].ultimate_owner_id}.svg`)||m(k,"src",Se),m(k,"alt","Ownership structure diagram"),xt(k,"width","100%"),xt(k,"border","1px solid #e5e7eb"),xt(k,"border-radius","6px"),xt(k,"background","white"),m(J,"href",We=`/pecos_puf_ownership_modeling_experiment/graphs/${c[0].ultimate_owner_id}.svg`),m(J,"target","_blank"),m(J,"rel","noopener"),m(W,"class","markdown"),m(W,"id","organizations-owned"),m(me,"class","markdown"),m(ue,"class","markdown"),m(ee,"class","markdown"),m(ee,"id","how-to-read-basis"),m(ce,"class","markdown"),m(pe,"class","markdown"),m(te,"class","markdown"),m(te,"id","organization-mix"),m(de,"class","markdown"),m(re,"class","markdown"),m(re,"id","owner-classification"),m(ge,"class","markdown"),m(Ae,"class","markdown"),m($e,"align","left"),m($e,"class","markdown"),m(qe,"align","left"),m(qe,"class","markdown"),m(he,"class","markdown"),m(ye,"align","left"),m(ye,"class","markdown"),m(Ie,"align","left"),m(Ie,"class","markdown"),m(ve,"class","markdown"),m(ke,"align","left"),m(ke,"class","markdown"),m(De,"align","left"),m(De,"class","markdown"),m(be,"class","markdown"),m(Ee,"align","left"),m(Ee,"class","markdown"),m(Pe,"align","left"),m(Pe,"class","markdown"),m(Te,"class","markdown"),m(X,"class","markdown"),m(ne,"class","markdown"),m(Ce,"class","markdown"),m(Ze,"class","markdown"),m(xe,"class","markdown"),m(Me,"class","markdown")},m(e,i){ae&&ae.m(e,i),l(e,a,i),Ke.m(document.head,null),$(document.head,_),$(document.head,r),ie&&ie.m(document.head,null),$(document.head,u),l(e,f,i),I&&I.m(e,i),l(e,s,i),l(e,t,i),$(t,h),$(h,O),l(e,A,i),z(T,e,i),l(e,q,i),l(e,x,i),$(x,N),$(x,j),$(j,Q),$(x,o),l(e,y,i),l(e,V,i),l(e,le,i),l(e,U,i),l(e,G,i),l(e,B,i),l(e,_e,i),l(e,J,i),$(J,k),l(e,et,i),l(e,Re,i),l(e,tt,i),l(e,W,i),l(e,rt,i),l(e,me,i),l(e,nt,i),l(e,ue,i),l(e,at,i),D&&D.m(e,i),l(e,Fe,i),z(fe,e,i),l(e,it,i),l(e,ee,i),l(e,st,i),l(e,ce,i),l(e,ot,i),l(e,pe,i),l(e,lt,i),l(e,te,i),l(e,_t,i),l(e,de,i),l(e,mt,i),P&&P.m(e,i),l(e,je,i),z(we,e,i),l(e,ut,i),l(e,re,i),l(e,ft,i),l(e,ge,i),l(e,ct,i),l(e,ne,i),$(ne,Ae),$(ne,Ht),$(ne,X),$(X,he),$(he,$e),$(he,zt),$(he,qe),$(qe,pt),$(X,Lt),$(X,ve),$(ve,ye),$(ve,Rt),$(ve,Ie),$(Ie,dt),$(X,At),$(X,be),$(be,ke),$(be,qt),$(be,De),$(De,wt),$(X,It),$(X,Te),$(Te,Ee),$(Te,Dt),$(Te,Pe),$(Pe,gt),l(e,ht,i),l(e,Ce,i),l(e,$t,i),l(e,Ze,i),l(e,vt,i),l(e,xe,i),l(e,yt,i),l(e,Me,i),Z=!0},p(e,[i]){typeof v<"u"&&v.title&&v.hide_title!==!0&&ae.p(e,i),Ke.p(e,i),typeof v=="object"&&ie.p(e,i),e[1]?I?(I.p(e,i),i&2&&b(I,1)):(I=hr(e),I.c(),b(I,1),I.m(s.parentNode,s)):I&&(Ot(),E(I,1,1,()=>{I=null}),Pt()),(!Z||i&2)&&C!==(C=e[1][0].ultimate_owner_name+"")&&Be(O,C);const Ye={};i&1073741826&&(Ye.$$scope={dirty:i,ctx:e}),T.$set(Ye),(!Z||i&2)&&S!==(S=(e[1][0].owner_state??"an unreported state")+"")&&Be(Q,S),(!Z||i&1&&!cr(k.src,Se=`/pecos_puf_ownership_modeling_experiment/graphs/${e[0].ultimate_owner_id}.svg`))&&m(k,"src",Se),(!Z||i&1&&We!==(We=`/pecos_puf_ownership_modeling_experiment/graphs/${e[0].ultimate_owner_id}.svg`))&&m(J,"href",We),e[2]?D?(D.p(e,i),i&4&&b(D,1)):(D=$r(e),D.c(),b(D,1),D.m(Fe.parentNode,Fe)):D&&(Ot(),E(D,1,1,()=>{D=null}),Pt());const Ve={};i&4&&(Ve.data=e[2]),i&1073741824&&(Ve.$$scope={dirty:i,ctx:e}),fe.$set(Ve),e[3]?P?(P.p(e,i),i&8&&b(P,1)):(P=vr(e),P.c(),b(P,1),P.m(je.parentNode,je)):P&&(Ot(),E(P,1,1,()=>{P=null}),Pt());const He={};i&8&&(He.data=e[3]),i&1073741824&&(He.$$scope={dirty:i,ctx:e}),we.$set(He),(!Z||i&2)&&Qe!==(Qe=(e[1][0].is_private_equity??"—")+"")&&Be(pt,Qe),(!Z||i&2)&&Ue!==(Ue=(e[1][0].is_reit??"—")+"")&&Be(dt,Ue),(!Z||i&2)&&Ge!==(Ge=(e[1][0].is_holding_company??"—")+"")&&Be(wt,Ge),(!Z||i&2)&&Xe!==(Xe=(e[1][0].is_chain_home_office??"—")+"")&&Be(gt,Xe)},i(e){Z||(b(I),b(T.$$.fragment,e),b(D),b(fe.$$.fragment,e),b(P),b(we.$$.fragment,e),Z=!0)},o(e){E(I),E(T.$$.fragment,e),E(D),E(fe.$$.fragment,e),E(P),E(we.$$.fragment,e),Z=!1},d(e){e&&(n(a),n(f),n(s),n(t),n(A),n(q),n(x),n(y),n(V),n(le),n(U),n(G),n(B),n(_e),n(J),n(et),n(Re),n(tt),n(W),n(rt),n(me),n(nt),n(ue),n(at),n(Fe),n(it),n(ee),n(st),n(ce),n(ot),n(pe),n(lt),n(te),n(_t),n(de),n(mt),n(je),n(ut),n(re),n(ft),n(ge),n(ct),n(ne),n(ht),n(Ce),n($t),n(Ze),n(vt),n(xe),n(yt),n(Me)),ae&&ae.d(e),Ke.d(e),n(_),n(r),ie&&ie.d(e),n(u),I&&I.d(e),H(T,e),D&&D.d(e),H(fe,e),P&&P.d(e),H(we,e)}}}const v={title:"Ultimate Owner"};function Gr(c,a,_){let r,u;pr(c,Ir,k=>_(18,r=k)),pr(c,gr,k=>_(23,u=k));let{data:f}=a,{data:s={},customFormattingSettings:t,__db:h,inputs:C}=f;Tr(gr,u="74e0936d9972a4cb7e26842a178f52c1",u);let O=zr(qr(C));Er(O.subscribe(k=>C=k)),Cr(Ar,{getCustomFormats:()=>t.customFormats||[]});const A=(k,Se)=>Pr(h.query,k,{query_name:Se});Lr(A);let T=r.params;xr(()=>!0);let q={initialData:void 0,initialError:void 0},x=Je`select
    ultimate_owner_id,
    ultimate_owner_name,
    owner_state,
    n_provider_orgs,
    n_hospitals,
    n_joint_ventures,
    n_corporation,
    n_llc,
    n_government,
    n_partnership,
    n_nonprofit,
    max_ownership_depth,
    is_private_equity,
    is_reit,
    is_holding_company,
    is_chain_home_office
from pecos.ultimate_owners
where ultimate_owner_id = '${T.ultimate_owner_id}'`,N=`select
    ultimate_owner_id,
    ultimate_owner_name,
    owner_state,
    n_provider_orgs,
    n_hospitals,
    n_joint_ventures,
    n_corporation,
    n_llc,
    n_government,
    n_partnership,
    n_nonprofit,
    max_ownership_depth,
    is_private_equity,
    is_reit,
    is_holding_company,
    is_chain_home_office
from pecos.ultimate_owners
where ultimate_owner_id = '${T.ultimate_owner_id}'`;s.owner_data&&(s.owner_data instanceof Error?q.initialError=s.owner_data:q.initialData=s.owner_data,s.owner_columns&&(q.knownColumns=s.owner_columns));let j,S=!1;const Q=Nt.createReactive({callback:k=>{_(1,j=k)},execFn:A},{id:"owner",...q});Q(N,{noResolve:x,...q}),globalThis[Symbol.for("owner")]={get value(){return j}};let o={initialData:void 0,initialError:void 0},y=Je`select
    org_name,
    org_type_structure,
    case proprietary_nonprofit
        when 'N' then 'Nonprofit'
        when 'P' then 'Proprietary'
        else proprietary_nonprofit
    end as profit_status,
    n_ccns,
    effective_pct,
    case pct_confidence
        when 'EXACT'      then 'Exact'
        when 'NORMALIZED' then 'Rescaled'
        when 'PARTIAL'    then 'Incomplete'
        else 'Not filed'
    end as pct_basis,
    ownership_depth,
    pecos_reported_depth,
    is_JV,
    n_ultimate_owners
from pecos.owner_organizations
where ultimate_owner_id = '${T.ultimate_owner_id}'
order by n_ccns desc, org_name`,V=`select
    org_name,
    org_type_structure,
    case proprietary_nonprofit
        when 'N' then 'Nonprofit'
        when 'P' then 'Proprietary'
        else proprietary_nonprofit
    end as profit_status,
    n_ccns,
    effective_pct,
    case pct_confidence
        when 'EXACT'      then 'Exact'
        when 'NORMALIZED' then 'Rescaled'
        when 'PARTIAL'    then 'Incomplete'
        else 'Not filed'
    end as pct_basis,
    ownership_depth,
    pecos_reported_depth,
    is_JV,
    n_ultimate_owners
from pecos.owner_organizations
where ultimate_owner_id = '${T.ultimate_owner_id}'
order by n_ccns desc, org_name`;s.organizations_data&&(s.organizations_data instanceof Error?o.initialError=s.organizations_data:o.initialData=s.organizations_data,s.organizations_columns&&(o.knownColumns=s.organizations_columns));let Oe,le=!1;const U=Nt.createReactive({callback:k=>{_(2,Oe=k)},execFn:A},{id:"organizations",...o});U(V,{noResolve:y,...o}),globalThis[Symbol.for("organizations")]={get value(){return Oe}};let Y={initialData:void 0,initialError:void 0},G=Je`select
    org_type_structure as structure,
    count(*) as organizations,
    sum(n_ccns) as hospitals
from pecos.owner_organizations
where ultimate_owner_id = '${T.ultimate_owner_id}'
group by org_type_structure
order by organizations desc`,B=`select
    org_type_structure as structure,
    count(*) as organizations,
    sum(n_ccns) as hospitals
from pecos.owner_organizations
where ultimate_owner_id = '${T.ultimate_owner_id}'
group by org_type_structure
order by organizations desc`;s.mix_data&&(s.mix_data instanceof Error?Y.initialError=s.mix_data:Y.initialData=s.mix_data,s.mix_columns&&(Y.knownColumns=s.mix_columns));let Ne,_e=!1;const J=Nt.createReactive({callback:k=>{_(3,Ne=k)},execFn:A},{id:"mix",...Y});return J(B,{noResolve:G,...Y}),globalThis[Symbol.for("mix")]={get value(){return Ne}},c.$$set=k=>{"data"in k&&_(4,f=k.data)},c.$$.update=()=>{c.$$.dirty&16&&_(5,{data:s={},customFormattingSettings:t,__db:h}=f,s),c.$$.dirty&32&&Rr.set(Object.keys(s).length>0),c.$$.dirty&262144&&_(0,T=r.params),c.$$.dirty&1&&_(7,x=Je`select
    ultimate_owner_id,
    ultimate_owner_name,
    owner_state,
    n_provider_orgs,
    n_hospitals,
    n_joint_ventures,
    n_corporation,
    n_llc,
    n_government,
    n_partnership,
    n_nonprofit,
    max_ownership_depth,
    is_private_equity,
    is_reit,
    is_holding_company,
    is_chain_home_office
from pecos.ultimate_owners
where ultimate_owner_id = '${T.ultimate_owner_id}'`),c.$$.dirty&1&&_(8,N=`select
    ultimate_owner_id,
    ultimate_owner_name,
    owner_state,
    n_provider_orgs,
    n_hospitals,
    n_joint_ventures,
    n_corporation,
    n_llc,
    n_government,
    n_partnership,
    n_nonprofit,
    max_ownership_depth,
    is_private_equity,
    is_reit,
    is_holding_company,
    is_chain_home_office
from pecos.ultimate_owners
where ultimate_owner_id = '${T.ultimate_owner_id}'`),c.$$.dirty&960&&(x||!S?x||(Q(N,{noResolve:x,...q}),_(9,S=!0)):Q(N,{noResolve:x})),c.$$.dirty&1&&_(11,y=Je`select
    org_name,
    org_type_structure,
    case proprietary_nonprofit
        when 'N' then 'Nonprofit'
        when 'P' then 'Proprietary'
        else proprietary_nonprofit
    end as profit_status,
    n_ccns,
    effective_pct,
    case pct_confidence
        when 'EXACT'      then 'Exact'
        when 'NORMALIZED' then 'Rescaled'
        when 'PARTIAL'    then 'Incomplete'
        else 'Not filed'
    end as pct_basis,
    ownership_depth,
    pecos_reported_depth,
    is_JV,
    n_ultimate_owners
from pecos.owner_organizations
where ultimate_owner_id = '${T.ultimate_owner_id}'
order by n_ccns desc, org_name`),c.$$.dirty&1&&_(12,V=`select
    org_name,
    org_type_structure,
    case proprietary_nonprofit
        when 'N' then 'Nonprofit'
        when 'P' then 'Proprietary'
        else proprietary_nonprofit
    end as profit_status,
    n_ccns,
    effective_pct,
    case pct_confidence
        when 'EXACT'      then 'Exact'
        when 'NORMALIZED' then 'Rescaled'
        when 'PARTIAL'    then 'Incomplete'
        else 'Not filed'
    end as pct_basis,
    ownership_depth,
    pecos_reported_depth,
    is_JV,
    n_ultimate_owners
from pecos.owner_organizations
where ultimate_owner_id = '${T.ultimate_owner_id}'
order by n_ccns desc, org_name`),c.$$.dirty&15360&&(y||!le?y||(U(V,{noResolve:y,...o}),_(13,le=!0)):U(V,{noResolve:y})),c.$$.dirty&1&&_(15,G=Je`select
    org_type_structure as structure,
    count(*) as organizations,
    sum(n_ccns) as hospitals
from pecos.owner_organizations
where ultimate_owner_id = '${T.ultimate_owner_id}'
group by org_type_structure
order by organizations desc`),c.$$.dirty&1&&_(16,B=`select
    org_type_structure as structure,
    count(*) as organizations,
    sum(n_ccns) as hospitals
from pecos.owner_organizations
where ultimate_owner_id = '${T.ultimate_owner_id}'
group by org_type_structure
order by organizations desc`),c.$$.dirty&245760&&(G||!_e?G||(J(B,{noResolve:G,...Y}),_(17,_e=!0)):J(B,{noResolve:G}))},[T,j,Oe,Ne,f,s,q,x,N,S,o,y,V,le,Y,G,B,_e,r]}class an extends Mr{constructor(a){super(),Hr(this,a,Gr,Ur,br,{data:4})}}export{an as component};
