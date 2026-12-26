/* mini3d: a tiny 3D point/line renderer on a 2D canvas (no WebGL needed, so it also runs on machines without a GPU).
   Used by the hero (a request flowing through Ghariza) and the game (the network you build). */
(function () {
  function rotY(p, a) { const c = Math.cos(a), s = Math.sin(a); return [p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c]; }
  function rotX(p, a) { const c = Math.cos(a), s = Math.sin(a); return [p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c]; }
  function css(name, el) { return getComputedStyle(el || document.documentElement).getPropertyValue(name).trim() || "#888"; }
  function Scene(canvas) {
    const ctx = canvas.getContext("2d");
    const self = { canvas, ctx, yaw: 0.5, pitch: -0.18, dist: 9, fov: 520, w: 0, h: 0, dpr: 1 };
    self.resize = function () {
      const r = canvas.getBoundingClientRect();
      self.dpr = Math.min(window.devicePixelRatio || 1, 2);
      self.w = Math.max(1, r.width); self.h = Math.max(1, r.height);
      canvas.width = Math.round(self.w * self.dpr); canvas.height = Math.round(self.h * self.dpr);
      ctx.setTransform(self.dpr, 0, 0, self.dpr, 0, 0);
      self.fov = Math.min(self.w, self.h * 1.6) * 0.95;
    };
    self.project = function (p) {
      let q = rotX(rotY(p, self.yaw), self.pitch);
      const z = q[2] + self.dist;
      const s = self.fov / Math.max(0.1, z);
      return { x: self.w / 2 + q[0] * s, y: self.h / 2 - q[1] * s, s, z };
    };
    self.clear = function () { ctx.clearRect(0, 0, self.w, self.h); };
    self.line = function (a, b, color, width, alpha) {
      const A = self.project(a), B = self.project(b);
      ctx.globalAlpha = alpha ?? 1; ctx.strokeStyle = color; ctx.lineWidth = width || 1;
      ctx.beginPath(); ctx.moveTo(A.x, A.y); ctx.lineTo(B.x, B.y); ctx.stroke(); ctx.globalAlpha = 1;
    };
    /** nodes: [{p:[x,y,z], r, color, alpha, glow, label}] drawn far-to-near */
    self.nodes = function (nodes) {
      const pr = nodes.map(n => ({ n, P: self.project(n.p) })).sort((a, b) => b.P.z - a.P.z);
      for (const { n, P } of pr) {
        const r = Math.max(1.2, (n.r || 0.08) * P.s);
        if (n.glow) { ctx.globalAlpha = 0.25 * n.glow; ctx.fillStyle = n.color; ctx.beginPath(); ctx.arc(P.x, P.y, r * 2.6, 0, 6.283); ctx.fill(); }
        ctx.globalAlpha = n.alpha ?? 1; ctx.fillStyle = n.color; ctx.beginPath(); ctx.arc(P.x, P.y, r, 0, 6.283); ctx.fill();
        if (n.label) {
          ctx.globalAlpha = Math.min(1, (n.alpha ?? 1) + 0.2); ctx.fillStyle = n.labelColor || css("--ink");
          ctx.font = `${n.bold ? "700 " : ""}${Math.max(10, Math.min(14, 0.17 * P.s))}px system-ui, sans-serif`;
          ctx.textAlign = "center"; ctx.fillText(n.label, P.x, P.y - r - 5);
        }
      }
      ctx.globalAlpha = 1;
    };
    // drag to rotate (mouse + touch), keyboard arrows when focused
    let drag = null;
    canvas.addEventListener("pointerdown", e => { drag = [e.clientX, e.clientY, self.yaw, self.pitch]; canvas.setPointerCapture(e.pointerId); self.userMoved = true; });
    canvas.addEventListener("pointermove", e => { if (!drag) return; self.yaw = drag[2] + (e.clientX - drag[0]) * 0.008; self.pitch = Math.max(-1.2, Math.min(1.2, drag[3] + (e.clientY - drag[1]) * 0.006)); self.dirty = true; });
    canvas.addEventListener("pointerup", () => { drag = null; });
    canvas.addEventListener("keydown", e => {
      const k = { ArrowLeft: [-0.12, 0], ArrowRight: [0.12, 0], ArrowUp: [0, -0.1], ArrowDown: [0, 0.1] }[e.key];
      if (k) { self.yaw += k[0]; self.pitch = Math.max(-1.2, Math.min(1.2, self.pitch + k[1])); self.userMoved = true; self.dirty = true; e.preventDefault(); }
    });
    self.resize();
    return self;
  }
  window.Mini3D = { Scene, css, rotY };
})();
