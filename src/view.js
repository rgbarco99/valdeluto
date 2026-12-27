// view.js — WebGL renderer: map with per-pixel occlusion, dialogue scenes with depth parallax, and the ink post-process.
"use strict";

const View = (() => {
  const W = 1280, H = 720, PPM = 135, ZOOM = 1.2 / 1.35;   // stage units, map pixels per metre, stage units per map pixel
  let gl, oCanvas, mProg = {}, oFbo, oFboTex, iFboW = 0, iFboH = 0, oWhite;
  const mTex = new Map();

  const sVert = "attribute vec2 p;uniform vec4 uRect;varying vec2 v;void main(){v=p;vec2 q=(uRect.xy+p*uRect.zw)/vec2(1280.,720.);gl_Position=vec4(q.x*2.-1.,1.-q.y*2.,0.,1.);}";
  const sNoise = "float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}";
  const mFrag = {
    // Room picture; flooded floors and submerged rooms get moving water
    room: `uniform sampler2D uTex,uY;uniform vec4 uView;uniform vec2 uSize;uniform float uTime,uFlood,uUnder;${sNoise}
      void main(){vec2 px=uView.xy+v*uView.zw;if(uUnder>.5)px+=vec2(sin(px.y*.017+uTime*1.1),cos(px.x*.013+uTime*.9))*3.2;vec2 t=px/uSize;
      if(t.x<0.||t.y<0.||t.x>1.||t.y>1.){gl_FragColor=vec4(.05,.043,.055,1.);return;}
      vec3 c=texture2D(uTex,t).rgb;float y=texture2D(uY,t).r;
      if(uFlood>0.&&y>.995){float w=ns(vec2(px.x*.012,px.y*.05+uTime*.35)+ns(px*.02+uTime*.12)*2.2);float r=smoothstep(.028,.0,abs(fract(w*3.4+uTime*.05)-.5))*smoothstep(.35,.75,ns(px*.011-uTime*.06));vec2 q=t+vec2(sin(px.y*.09+uTime*2.),0.)*.0016;vec3 d=texture2D(uTex,q).rgb*.34;c=mix(c,mix(d,vec3(.05,.043,.055),.45),uFlood);c=mix(c,vec3(.92,.9,.84),r*uFlood);}
      gl_FragColor=vec4(c,1.);}`,
    // Character: discards the pixels hidden by furniture that stands closer to the viewer
    sprite: `uniform sampler2D uTex,uY;uniform vec4 uCell,uPx;uniform vec2 uSize;uniform float uFoot,uAlpha,uWade,uGhost,uTime;${sNoise}
      void main(){vec2 px=uPx.xy+v*uPx.zw;float y=texture2D(uY,px/uSize).r*255.;if(y<254.&&y<uFoot-2.5)discard;
      if(uWade>0.&&v.y>1.-uWade+sin(px.x*.2+uTime*3.)*.008)discard;
      vec2 u=v;if(uGhost>.5)u.x+=sin(v.y*30.+uTime*5.)*.012;vec4 c=texture2D(uTex,uCell.xy+u*uCell.zw);float a=c.a*uAlpha;if(uGhost>.5)a*=.55+.45*ns(px*.08+uTime*2.);if(a<.02)discard;gl_FragColor=vec4(c.rgb,a);}`,
    shadow: "void main(){vec2 q=(v-.5)*2.;float d=length(q);float s=abs(fract((gl_FragCoord.x*.5+gl_FragCoord.y)*.16)-.5)*2.;float k=1.-d;gl_FragColor=vec4(.05,.043,.055,step(s,k*1.7)*step(d,1.)*.85);}",
    plain: "uniform sampler2D uTex;uniform float uAlpha;uniform vec4 uCell;void main(){vec4 c=texture2D(uTex,uCell.xy+v*uCell.zw);gl_FragColor=vec4(c.rgb,c.a*uAlpha);}",
    // Picture with a depth map: near things move more than far ones
    depth: `uniform sampler2D uTex,uDep;uniform vec2 uLook;uniform float uAmp,uFace,uAlpha,uTime,uUnder;uniform vec4 uCrop;
      void main(){vec2 t=uCrop.xy+v*uCrop.zw;if(uUnder>.5)t+=vec2(sin(t.y*22.+uTime*1.1),cos(t.x*18.+uTime*.8))*.0022;vec2 o=vec2(0.);for(int i=0;i<4;i++){float d=texture2D(uDep,t+o).r;o=uLook*(uFace>.5?(.55-d):(.62-d))*uAmp;}vec4 c=texture2D(uTex,t+o);gl_FragColor=vec4(c.rgb,c.a*uAlpha);}`,
    // Ink pass: darkness becomes engraving, the flash turns the plate into its negative
    post: `uniform sampler2D uTex;uniform vec2 uRes;uniform vec3 uLight[10];uniform float uAmb,uNeg,uFlash,uFade,uTime,uGrain,uVig,uSplit;uniform vec2 uShake;${sNoise}
      void main(){vec2 st=v*vec2(1280.,720.)+uShake;vec2 t=vec2(st.x/1280.,1.-st.y/720.);vec3 c=texture2D(uTex,t).rgb;
      float L=uAmb;for(int i=0;i<10;i++){if(uLight[i].z<=0.)continue;vec2 d=(st-uLight[i].xy)*vec2(1.,1.28);float q=length(d)/uLight[i].z;L+=max(0.,1.-q*q)*1.15;}
      vec2 e=(v-.5)*vec2(1.,.92);L-=uVig*smoothstep(.36,.78,length(e));L=clamp(L,0.,1.)+uFlash;
      float w=ns(st*.013)*9.+ns(st*.05)*2.;float s=abs(fract((st.x*.52+st.y*.85+w)/6.2)-.5)*2.;float s2=abs(fract((st.x*-.62+st.y*.78+w)/6.8)-.5)*2.;
      float dk=1.-L;float k=max(smoothstep(-.12,.12,dk*1.25-.12-s),smoothstep(-.12,.12,dk*1.6-.85-s2));k=max(k,smoothstep(.8,.97,dk));
      vec3 ink=vec3(.05,.043,.055);bool red=c.r>.36&&c.r>c.g*2.;float rr=smoothstep(.06,.2,c.r-max(c.g,c.b));vec3 gy=c.r-max(c.g,c.b)>.06?vec3(max(c.g,c.b)):c;c=mix(c,ink+c*(red?.5:.12),k);
      vec3 n=mix(vec3(.93,.9,.84)-mix(gy,c,step(rr,.01))*.94,vec3(.86,.06,.09),rr);c=mix(c,n,uNeg);
      float g=ns(st*.9+uTime*7.)-.5;c+=g*uGrain;c=mix(c,vec3(1.),clamp(uFlash,0.,1.)*.85);c=mix(ink,c,uFade);gl_FragColor=vec4(c,1.);}`,
  };
  const compile = (sName) => {
    const mk = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(sName + ": " + gl.getShaderInfoLog(o)); return o; };
    const p = gl.createProgram(); gl.attachShader(p, mk(gl.VERTEX_SHADER, sVert)); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, "precision highp float;varying vec2 v;" + mFrag[sName])); gl.bindAttribLocation(p, 0, "p"); gl.linkProgram(p);
    const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const k = gl.getActiveUniform(p, i).name; u[k.replace("[0]", "")] = gl.getUniformLocation(p, k); }
    return { p, u };
  };
  const init = (oEl) => {
    oCanvas = oEl; gl = oCanvas.getContext("webgl", { alpha: false, antialias: false, preserveDrawingBuffer: true }); if (!gl) return false;
    for (const k of Object.keys(mFrag)) mProg[k] = compile(k);
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    oFbo = gl.createFramebuffer(); oFboTex = gl.createTexture(); oWhite = upload(new ImageData(new Uint8ClampedArray([128, 128, 128, 255]), 1, 1)); return true;
  };
  const resize = (w, h) => {
    oCanvas.width = iFboW = w; oCanvas.height = iFboH = h; gl.bindTexture(gl.TEXTURE_2D, oFboTex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); params(gl.LINEAR);
    gl.bindFramebuffer(gl.FRAMEBUFFER, oFbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, oFboTex, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  };
  const params = (f) => { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f); };
  const upload = (oSrc, bNearest, oInto) => { const t = oInto || gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, oSrc); params(bNearest ? gl.NEAREST : gl.LINEAR); return t; };

  // ---------- Assets ----------
  const image = (sUrl) => new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => { console.warn("missing", sUrl); ok(null); }; i.src = sUrl; });
  // The library has a second version, with the armchair still empty
  // and the dining room another one, with somebody at the head of the table
  let bAlive = false, bGuest = false;
  const alive = (b, g) => { bAlive = b; bGuest = !!g; };
  const tex = (sPath, bNearest) => {
    const sUrl = bAlive && /(map|bg)\/biblioteca(_d)?\.webp$/.test(sPath) ? sPath.replace("biblioteca", "biblioteca0") : bGuest && /(map|bg)\/comedor(_d)?\.webp$/.test(sPath) ? sPath.replace("comedor", "comedor1") : sPath;
    if (!mTex.has(sUrl)) { const o = { t: null, w: 1, h: 1, used: 0 }; o.ready = image(sUrl).then((i) => { if (i) { o.t = upload(i, bNearest); o.w = i.width; o.h = i.height; } else o.t = oWhite; return o; }); mTex.set(sUrl, o); }
    const o = mTex.get(sUrl); o.used = performance.now(); return o;
  };
  // Keep video memory bounded: drop the pictures that have not been used lately
  const trim = (n = 24) => { if (mTex.size <= n) return; [...mTex.entries()].filter(([, o]) => o.t && o.t !== oWhite).sort((a, b) => a[1].used - b[1].used).slice(0, mTex.size - n).forEach(([k, o]) => { if (performance.now() - o.used > 4000) { gl.deleteTexture(o.t); mTex.delete(k); } }); };

  const use = (s) => { const o = mProg[s]; gl.useProgram(o.p); return o.u; };
  const bind = (u, i, t) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t || oWhite); gl.uniform1i(u, i); };
  const quad = (u, x, y, w, h) => { gl.uniform4f(u.uRect, x, y, w, h); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
  const begin = () => { gl.bindFramebuffer(gl.FRAMEBUFFER, oFbo); gl.viewport(0, 0, iFboW, iFboH); gl.clearColor(0.05, 0.043, 0.055, 1); gl.clear(gl.COLOR_BUFFER_BIT); };

  // World metres -> stage units, given the camera
  const project = (oMap, oCam, x, y, z = 0) => [(oMap.px[0] / 2 + x * PPM) * ZOOM - oCam.x, (oMap.y0 - y * oMap.sy - z * oMap.sz) * ZOOM - oCam.y];
  const camera = (oMap, x, y) => { const w = oMap.px[0] * ZOOM, h = oMap.px[1] * ZOOM, cx = (oMap.px[0] / 2 + x * PPM) * ZOOM, cy = (oMap.y0 - y * oMap.sy - 0.6 * oMap.sz) * ZOOM; const lim = (c, s, v) => (s <= v ? (s - v) / 2 : Math.max(0, Math.min(s - v, c - v / 2))); return { x: lim(cx, w, W), y: lim(cy, h, H) }; };

  // o: map, sRoom, cam, time, flood, under, sprites[], marks[]
  const map = (o) => {
    begin(); const t = tex(`assets/map/${o.sRoom}.webp`), y = tex(`assets/map/${o.sRoom}_y.png`, true), m = o.oMap; if (!t.t || !y.t) return false;
    let u = use("room"); bind(u.uTex, 0, t.t); bind(u.uY, 1, y.t); gl.uniform4f(u.uView, o.cam.x / ZOOM, o.cam.y / ZOOM, W / ZOOM, H / ZOOM); gl.uniform2f(u.uSize, m.px[0], m.px[1]); gl.uniform1f(u.uTime, o.time); gl.uniform1f(u.uFlood, o.flood || 0); gl.uniform1f(u.uUnder, o.under ? 1 : 0); quad(u, 0, 0, W, H);
    for (const k of o.marks || []) { const p = project(m, o.cam, k.x, k.y, k.z || 0); u = use("plain"); bind(u.uTex, 0, k.tex); gl.uniform1f(u.uAlpha, k.alpha); gl.uniform4f(u.uCell, ...k.cell); quad(u, p[0] - k.w / 2, p[1] - k.h / 2, k.w, k.h * k.cell[3]); }
    for (const s of [...o.sprites].sort((a, b) => b.y - a.y)) {
      const e = tex(`assets/spr/${s.who}.webp`); if (!e.t) continue; const p = project(m, o.cam, s.x, s.y), fw = 168, fh = 202, w = fw * ZOOM, h = fh * ZOOM, foot = 32.4 * ZOOM;
      if (!s.ghost && !o.under && !o.flood) { u = use("shadow"); quad(u, p[0] - 28, p[1] - 12, 62, 27); }
      u = use("sprite"); bind(u.uTex, 0, e.t); bind(u.uY, 1, y.t); const cw = fw / e.w, ch = fh / e.h, bFlip = s.dir === "l", iRow = s.dir === "u" ? 1 : s.dir === "d" ? 0 : 2;
      gl.uniform4f(u.uCell, (s.frame + (bFlip ? 1 : 0)) * cw, iRow * ch, bFlip ? -cw : cw, ch); const x0 = p[0] - w / 2, y0 = p[1] + foot - h + (s.bob || 0);
      gl.uniform4f(u.uPx, (x0 + o.cam.x) / ZOOM, (y0 + o.cam.y) / ZOOM, fw, fh); gl.uniform2f(u.uSize, m.px[0], m.px[1]); gl.uniform1f(u.uFoot, s.y / m.d * 250); gl.uniform1f(u.uAlpha, s.alpha === undefined ? 1 : s.alpha); gl.uniform1f(u.uWade, o.flood ? 0.17 + o.flood * 0.1 : 0); gl.uniform1f(u.uGhost, s.ghost ? 1 : 0); gl.uniform1f(u.uTime, o.time); quad(u, x0, y0, w, h);
    }
    return true;
  };
  // Dialogue scene or full-page plate. o: kind ("bg" | "cg"), id, look, zoom, face {tex, dep, ...}, time, under
  const scene = (o) => {
    begin(); const bPlain = o.kind === "zoom" || ["foto", "fotoentera"].includes(o.id); if (o.id !== "negro") {
      const t = tex(`assets/${o.kind}/${o.id}.webp`), d = bPlain ? { t: oWhite } : tex(`assets/${o.kind}/${o.id}_d.webp`); if (t.t && d.t) { const u = use("depth"), z = 0.93 / (o.zoom || 1); bind(u.uTex, 0, t.t); bind(u.uDep, 1, d.t); gl.uniform4f(u.uCrop, 0.5 - z / 2 + o.look[0] * 0.012, 0.5 - z / 2 + o.look[1] * 0.012, z, z); gl.uniform2f(u.uLook, o.look[0], o.look[1]); gl.uniform1f(u.uAmp, 0.03); gl.uniform1f(u.uFace, 0); gl.uniform1f(u.uAlpha, o.alpha === undefined ? 1 : o.alpha); gl.uniform1f(u.uTime, o.time); gl.uniform1f(u.uUnder, o.under ? 1 : 0); quad(u, 0, 0, W, H); }
    }
    if (o.face && o.face.tex) { const f = o.face, u = use("depth"), h = 868 * f.scale, w = h * 860 / 960; bind(u.uTex, 0, f.tex); bind(u.uDep, 1, f.dep); gl.uniform4f(u.uCrop, 0, 0, 1, 1); gl.uniform2f(u.uLook, -o.look[0] * 1.1, -o.look[1] * 0.7); gl.uniform1f(u.uAmp, 0.05); gl.uniform1f(u.uFace, 1); gl.uniform1f(u.uAlpha, f.alpha); gl.uniform1f(u.uTime, 0); gl.uniform1f(u.uUnder, 0); quad(u, f.x - w / 2 - o.look[0] * 16, f.y - o.look[1] * 6, w, h); }
  };
  const post = (o) => {
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, iFboW, iFboH); const u = use("post"); bind(u.uTex, 0, oFboTex); const a = new Float32Array(30); (o.lights || []).slice(0, 10).forEach((l, i) => a.set(l, i * 3)); gl.uniform3fv(u.uLight, a);
    gl.uniform1f(u.uAmb, o.amb); gl.uniform1f(u.uNeg, o.neg || 0); gl.uniform1f(u.uFlash, o.flash || 0); gl.uniform1f(u.uFade, o.fade === undefined ? 1 : o.fade); gl.uniform1f(u.uTime, o.time % 100); gl.uniform1f(u.uGrain, 0.05); gl.uniform1f(u.uVig, o.vig || 0); gl.uniform2f(u.uShake, ...(o.shake || [0, 0])); quad(u, 0, 0, W, H);
  };
  return { W, H, ZOOM, init, resize, alive, tex, image, upload, trim, project, camera, map, scene, post };
})();
