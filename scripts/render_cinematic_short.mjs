#!/usr/bin/env node
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { spawn } from 'child_process';

const require = createRequire(import.meta.url);
const { createCanvas } = require('/home/antigravity/.gemini/skills/toi-style/node_modules/@napi-rs/canvas');

const W = 1080;
const H = 1920;
const FPS = 30;

// Deterministic PRNG for textures, rain, embers, and grain
function mulberry32(a) {
  return function () {
    let t = (a += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// 3D perspective projection (world units -> screen px)
function project(wx, wy, wz, cam) {
  const dx = wx - cam.x;
  const dy = wy - cam.y;
  const dz = wz - cam.z;
  // Simple yaw/pitch camera
  const cy = Math.cos(cam.yaw || 0), sy = Math.sin(cam.yaw || 0);
  const rx = dx * cy - dz * sy;
  const rz = dx * sy + dz * cy;
  const cp = Math.cos(cam.pitch || 0), sp = Math.sin(cam.pitch || 0);
  const ry = dy * cp - rz * sp;
  const fz = dy * sp + rz * cp;
  const depth = Math.max(0.4, fz + (cam.fovDist || 6.5));
  const scale = (cam.focal || 1100) / depth;
  return {
    x: W * 0.5 + rx * scale,
    y: H * 0.54 - ry * scale,
    s: scale,
    z: depth,
  };
}

// Draw a 3D-shaded capsule limb with specular highlight & rim light
function drawLimb3D(ctx, p1, p2, rWorld, baseCol, rimCol, cam) {
  const a = project(p1[0], p1[1], p1[2], cam);
  const b = project(p2[0], p2[1], p2[2], cam);
  const w = Math.max(3, rWorld * ((a.s + b.s) * 0.5));
  const dx = b.x - a.x, dy = b.y - a.y;
  const len = Math.hypot(dx, dy) || 1;
  const nx = -dy / len, ny = dx / len;

  ctx.save();
  ctx.lineCap = 'round';
  // Base shadow/core
  ctx.strokeStyle = baseCol;
  ctx.lineWidth = w;
  ctx.beginPath();
  ctx.moveTo(a.x, a.y);
  ctx.lineTo(b.x, b.y);
  ctx.stroke();

  // Specular / PBR sheen
  ctx.strokeStyle = 'rgba(255,255,255,0.22)';
  ctx.lineWidth = Math.max(1.5, w * 0.32);
  ctx.beginPath();
  ctx.moveTo(a.x + nx * w * 0.16, a.y + ny * w * 0.16);
  ctx.lineTo(b.x + nx * w * 0.16, b.y + ny * w * 0.16);
  ctx.stroke();

  // Rim light edge
  ctx.strokeStyle = rimCol;
  ctx.lineWidth = Math.max(1.5, w * 0.2);
  ctx.beginPath();
  ctx.moveTo(a.x - nx * w * 0.36, a.y - ny * w * 0.36);
  ctx.lineTo(b.x - nx * w * 0.36, b.y - ny * w * 0.36);
  ctx.stroke();
  ctx.restore();
}

// Draw articulated 3D-shaded Stickman figure
function drawCharacter3D(ctx, opts, cam, isReflection = false) {
  const {
    x = 0, y = 0, z = 0,
    scale = 1,
    bodyCol = '#1c2434',
    rimCol = '#38bdf8',
    eyeCol = '#38bdf8',
    pose = 'idle', // idle, walk, kneel, carry, climb, fall, stand
    phase = 0,
    facing = 1,
    hasBrick = false,
    brickCol = '#fbbf24',
  } = opts;

  const S = scale * (isReflection ? -1 : 1);
  const Y0 = isReflection ? -y : y;
  const pt = (lx, ly, lz) => [x + lx * scale * facing, Y0 + ly * S, z + lz * scale];

  let hipY = 0.95, torsoLean = 0, headTilt = 0;
  let lFoot = [-0.18, 0, 0], rFoot = [0.18, 0, 0];
  let lKnee = [-0.16, 0.48, 0.05], rKnee = [0.16, 0.48, -0.05];
  let lHand = [-0.32, 0.85, 0.1], rHand = [0.32, 0.85, -0.1];
  let lElbow = [-0.28, 1.18, 0], rElbow = [0.28, 1.18, 0];

  if (pose === 'walk') {
    const sw = Math.sin(phase);
    const cw = Math.cos(phase);
    hipY = 0.95 + Math.abs(cw) * 0.04;
    torsoLean = 0.08;
    lFoot = [sw * 0.34, Math.max(0, -cw * 0.14), 0.06];
    rFoot = [-sw * 0.34, Math.max(0, cw * 0.14), -0.06];
    lKnee = [sw * 0.18 + 0.08, 0.5, 0.06];
    rKnee = [-sw * 0.18 + 0.08, 0.5, -0.06];
    lHand = [-sw * 0.32, 0.95, 0.12];
    rHand = [sw * 0.32, 0.95, -0.12];
  } else if (pose === 'kneel') {
    hipY = 0.58;
    torsoLean = 0.55;
    lFoot = [-0.35, 0.05, 0.1];
    rFoot = [0.25, 0.05, -0.1];
    lKnee = [-0.05, 0.12, 0.1];
    rKnee = [0.22, 0.36, -0.1];
    lHand = [0.45, 0.06, 0.15];
    rHand = [0.45, 0.06, -0.15];
    lElbow = [0.32, 0.38, 0.15];
    rElbow = [0.32, 0.38, -0.15];
  } else if (pose === 'carry') {
    const sw = Math.sin(phase);
    hipY = 0.90 + Math.abs(Math.cos(phase)) * 0.03;
    torsoLean = 0.18;
    lFoot = [sw * 0.28, Math.max(0, -Math.cos(phase) * 0.1), 0.06];
    rFoot = [-sw * 0.28, Math.max(0, Math.cos(phase) * 0.1), -0.06];
    lKnee = [sw * 0.14 + 0.08, 0.46, 0.06];
    rKnee = [-sw * 0.14 + 0.08, 0.46, -0.06];
    lElbow = [0.22, 1.25, 0.18];
    rElbow = [0.22, 1.25, -0.18];
    lHand = [0.36, 1.48, 0.15];
    rHand = [0.36, 1.48, -0.15];
  } else if (pose === 'climb') {
    const sw = Math.sin(phase);
    hipY = 0.92;
    torsoLean = 0.15;
    lFoot = [-0.14, 0.15 + Math.max(0, sw) * 0.28, 0.1];
    rFoot = [0.14, 0.15 + Math.max(0, -sw) * 0.28, -0.1];
    lKnee = [-0.2, 0.55 + Math.max(0, sw) * 0.18, 0.15];
    rKnee = [0.2, 0.55 + Math.max(0, -sw) * 0.18, -0.15];
    lElbow = [-0.22, 1.45 - sw * 0.2, 0.15];
    rElbow = [0.22, 1.45 + sw * 0.2, -0.15];
    lHand = [-0.15, 1.82 - sw * 0.25, 0.18];
    rHand = [0.15, 1.82 + sw * 0.25, -0.18];
  } else if (pose === 'stand') {
    hipY = 0.98;
    torsoLean = -0.05;
    lHand = [-0.42, 1.15 + Math.sin(phase) * 0.05, 0.08];
    rHand = [0.42, 1.15 - Math.sin(phase) * 0.05, -0.08];
  } else if (pose === 'fall') {
    hipY = 0.65;
    torsoLean = -0.65;
    lFoot = [0.25, 0.25, 0.1];
    rFoot = [0.4, 0.1, -0.1];
    lHand = [-0.45, 1.45, 0.2];
    rHand = [-0.35, 1.55, -0.2];
  }

  const hip = pt(0, hipY, 0);
  const chest = pt(torsoLean * 0.55, hipY + 0.58, 0);
  const neck = pt(torsoLean * 0.68, hipY + 0.70, 0);
  const head = pt(torsoLean * 0.75 + headTilt, hipY + 0.92, 0);

  if (isReflection) ctx.save(), (ctx.globalAlpha *= 0.26);

  // Legs
  drawLimb3D(ctx, hip, pt(...lKnee), 0.065, bodyCol, rimCol, cam);
  drawLimb3D(ctx, pt(...lKnee), pt(...lFoot), 0.055, bodyCol, rimCol, cam);
  drawLimb3D(ctx, hip, pt(...rKnee), 0.065, bodyCol, rimCol, cam);
  drawLimb3D(ctx, pt(...rKnee), pt(...rFoot), 0.055, bodyCol, rimCol, cam);

  // Torso & shoulders
  drawLimb3D(ctx, hip, chest, 0.11, bodyCol, rimCol, cam);
  drawLimb3D(ctx, chest, neck, 0.06, bodyCol, rimCol, cam);

  // Arms
  drawLimb3D(ctx, chest, pt(...lElbow), 0.052, bodyCol, rimCol, cam);
  drawLimb3D(ctx, pt(...lElbow), pt(...lHand), 0.045, bodyCol, rimCol, cam);
  drawLimb3D(ctx, chest, pt(...rElbow), 0.052, bodyCol, rimCol, cam);
  drawLimb3D(ctx, pt(...rElbow), pt(...rHand), 0.045, bodyCol, rimCol, cam);

  // 3D Head sphere with PBR specular + rim + glowing eyes
  const hp = project(head[0], head[1], head[2], cam);
  const hr = Math.max(10, 0.21 * scale * hp.s);
  const grad = ctx.createRadialGradient(
    hp.x - hr * 0.3, hp.y - hr * 0.3, hr * 0.1,
    hp.x, hp.y, hr
  );
  grad.addColorStop(0, '#475569');
  grad.addColorStop(0.55, bodyCol);
  grad.addColorStop(1, '#090d16');
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.arc(hp.x, hp.y, hr, 0, Math.PI * 2);
  ctx.fill();

  // Rim arc on head
  ctx.strokeStyle = rimCol;
  ctx.lineWidth = Math.max(2, hr * 0.09);
  ctx.beginPath();
  ctx.arc(hp.x, hp.y, hr * 0.96, -Math.PI * 0.85, Math.PI * 0.25);
  ctx.stroke();

  // Glowing eyes (emissive)
  if (!isReflection) {
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    const ex = hp.x + facing * hr * 0.28;
    const ey = hp.y - hr * 0.08;
    for (const off of [-hr * 0.18, hr * 0.16]) {
      const eg = ctx.createRadialGradient(ex + off * 0.4, ey, 1, ex + off * 0.4, ey, hr * 0.35);
      eg.addColorStop(0, '#ffffff');
      eg.addColorStop(0.35, eyeCol);
      eg.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = eg;
      ctx.beginPath();
      ctx.arc(ex + off * 0.4, ey, hr * 0.35, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  // Optional glowing brick prop
  if (hasBrick) {
    const bp = project(
      x + 0.36 * scale * facing,
      Y0 + 1.62 * S,
      z,
      cam
    );
    const bw = 0.42 * scale * bp.s;
    const bh = 0.24 * scale * bp.s;
    ctx.save();
    ctx.fillStyle = brickCol;
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2;
    ctx.fillRect(bp.x - bw * 0.5, bp.y - bh * 0.5, bw, bh);
    ctx.strokeRect(bp.x - bw * 0.5, bp.y - bh * 0.5, bw, bh);
    if (!isReflection) {
      ctx.globalCompositeOperation = 'lighter';
      const bg = ctx.createRadialGradient(bp.x, bp.y, 4, bp.x, bp.y, bw * 1.1);
      bg.addColorStop(0, brickCol + '88');
      bg.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = bg;
      ctx.beginPath();
      ctx.arc(bp.x, bp.y, bw * 1.1, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  if (isReflection) ctx.restore();
}

// Draw 3D-shaded glowing box / pillar / cage bar
function drawBox3D(ctx, cx, cy, cz, w, h, d, col, glowCol, cam) {
  const c = project(cx, cy, cz, cam);
  const pw = w * c.s;
  const ph = h * c.s;
  ctx.save();
  const g = ctx.createLinearGradient(c.x - pw * 0.5, c.y - ph * 0.5, c.x + pw * 0.5, c.y + ph * 0.5);
  g.addColorStop(0, col);
  g.addColorStop(1, '#090d16');
  ctx.fillStyle = g;
  ctx.fillRect(c.x - pw * 0.5, c.y - ph * 0.5, pw, ph);
  if (glowCol) {
    ctx.strokeStyle = glowCol;
    ctx.lineWidth = Math.max(2, pw * 0.05);
    ctx.strokeRect(c.x - pw * 0.5, c.y - ph * 0.5, pw, ph);
  }
  ctx.restore();
}

// Render scene backgrounds + volumetric fog + planar floor + rain/embers
function renderScene(ctx, spec, t, dur, rainDrops) {
  const theme = spec.theme || 'neon_alley';
  const p = Math.min(1, Math.max(0, t / dur));

  // Camera dolly & subtle handheld breath
  const cam = {
    x: Math.sin(t * 0.45) * 0.18 + (spec.camPanX || 0) * p,
    y: 1.55 + Math.cos(t * 0.6) * 0.05,
    z: -0.6 + (spec.camZoom || 0.8) * p,
    yaw: Math.sin(t * 0.25) * 0.04,
    pitch: -0.05,
    fovDist: 6.2,
    focal: 1080,
  };

  // 1. Sky / Backdrop gradient + Volumetric Fog
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  if (theme === 'neon_alley') {
    bg.addColorStop(0, '#050814');
    bg.addColorStop(0.55, '#0f172a');
    bg.addColorStop(1, '#020617');
  } else if (theme === 'golden_stairs') {
    bg.addColorStop(0, '#1e1b2e');
    bg.addColorStop(0.5, '#3b2439');
    bg.addColorStop(1, '#0f172a');
  } else if (theme === 'mirror_cage') {
    bg.addColorStop(0, '#0b0618');
    bg.addColorStop(0.55, '#190e33');
    bg.addColorStop(1, '#06030f');
  } else {
    bg.addColorStop(0, '#06121a');
    bg.addColorStop(0.55, '#0f232e');
    bg.addColorStop(1, '#04090d');
  }
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // Volumetric light cone / god-ray
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  const coneCol =
    theme === 'golden_stairs' ? 'rgba(251,191,36,0.14)' :
    theme === 'mirror_cage' ? 'rgba(217,70,239,0.14)' :
    theme === 'deep_pit' ? 'rgba(34,211,238,0.16)' :
    'rgba(56,189,248,0.14)';
  const cg = ctx.createLinearGradient(W * 0.5, 140, W * 0.5, H * 0.65);
  cg.addColorStop(0, coneCol);
  cg.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = cg;
  ctx.beginPath();
  ctx.moveTo(W * 0.36, 120);
  ctx.lineTo(W * 0.64, 120);
  ctx.lineTo(W * 0.96, H * 0.72);
  ctx.lineTo(W * 0.04, H * 0.72);
  ctx.closePath();
  ctx.fill();
  ctx.restore();

  // 2. Planar reflective wet floor (y = 0)
  const horizon = project(0, 0, 12, cam).y;
  const floorGrad = ctx.createLinearGradient(0, horizon, 0, H);
  floorGrad.addColorStop(0, '#070b14');
  floorGrad.addColorStop(0.4, '#0d1526');
  floorGrad.addColorStop(1, '#03060c');
  ctx.fillStyle = floorGrad;
  ctx.fillRect(0, horizon, W, H - horizon);

  // Perspective wet-floor grid lines
  ctx.save();
  ctx.strokeStyle = 'rgba(148,163,184,0.12)';
  ctx.lineWidth = 2;
  for (let gx = -6; gx <= 6; gx += 1.5) {
    const a = project(gx, 0, -2, cam);
    const b = project(gx, 0, 12, cam);
    ctx.beginPath();
    ctx.moveTo(a.x, a.y);
    ctx.lineTo(b.x, b.y);
    ctx.stroke();
  }
  ctx.restore();

  // 3. Scene-specific actors + Planar Reflections
  const actors = [];
  if (spec.sceneId === 'bridge') {
    const standUp = p > 0.58;
    const standProgress = Math.min(1, Math.max(0, (p - 0.58) / 0.14));
    // Hero
    actors.push({
      x: 0,
      y: 0,
      z: 2.2,
      scale: 1.05,
      bodyCol: '#1e293b',
      rimCol: standUp ? '#fbbf24' : '#38bdf8',
      eyeCol: standUp ? '#fbbf24' : '#38bdf8',
      pose: standUp ? 'stand' : 'kneel',
      phase: t * 4,
      facing: 1,
    });
    // Walkers stepping over him (and falling after standUp)
    for (let i = 0; i < 3; i++) {
      const wx = ((t * 0.9 + i * 1.4) % 4.4) - 2.2;
      const wy = standUp ? Math.max(-0.5, 0.7 - standProgress * 1.4) : (Math.abs(wx) < 0.7 ? 0.65 : 0);
      actors.push({
        x: wx,
        y: wy,
        z: 2.6 + i * 0.35,
        scale: 0.92,
        bodyCol: '#0f172a',
        rimCol: '#f43f5e',
        eyeCol: '#f43f5e',
        pose: standUp ? 'fall' : 'walk',
        phase: t * 6 + i,
        facing: 1,
      });
    }
  } else if (spec.sceneId === 'bricks') {
    // 4 climbers on glowing steps
    for (let i = 0; i < 4; i++) {
      const sx = -1.35 + i * 0.9;
      const sy = i * 0.25 + (i === 3 ? p * 1.25 : Math.min(0.45, p * 0.9));
      const dropped = i < 3 && p > 0.35 + i * 0.1;
      actors.push({
        x: sx,
        y: sy,
        z: 2.8 + (3 - i) * 0.3,
        scale: 0.88,
        bodyCol: '#1e293b',
        rimCol: i === 3 ? '#fbbf24' : '#64748b',
        eyeCol: i === 3 ? '#fbbf24' : '#94a3b8',
        pose: dropped ? 'idle' : 'carry',
        phase: t * 5 + i,
        facing: 1,
        hasBrick: !dropped,
        brickCol: '#fbbf24',
      });
    }
  } else if (spec.sceneId === 'cage') {
    // Neon cage bars (open on the right/back)
    const pullBack = Math.max(0, (p - 0.55) / 0.45);
    cam.z = -0.5 - pullBack * 2.4;
    for (let bx of [-1.0, -0.5, 0.0, 0.5]) {
      drawBox3D(ctx, bx, 1.3, 1.9, 0.06, 2.6, 0.06, '#1e1b4b', '#d946ef', cam);
    }
    actors.push({
      x: p > 0.72 ? (p - 0.72) * 3.5 : Math.sin(t * 6) * 0.08,
      y: 0,
      z: 2.5,
      scale: 1.05,
      bodyCol: '#1e1b4b',
      rimCol: p > 0.72 ? '#22d3ee' : '#e879f9',
      eyeCol: p > 0.72 ? '#22d3ee' : '#f472b6',
      pose: p > 0.72 ? 'walk' : 'idle',
      phase: t * 6,
      facing: 1,
    });
  } else {
    // 4-way pit race: Motivation, Ego, Obsession, Discipline
    const cols = ['#fbbf24', '#f43f5e', '#a855f7', '#22d3ee'];
    const curves = [
      p < 0.4 ? p * 2.2 : 0.88 - (p - 0.4) * 0.7, // Motivation sprints then fades
      p < 0.5 ? p * 1.4 : 0.7 - (p - 0.5) * 0.8,  // Ego slips
      p < 0.65 ? p * 1.3 : 0.85,                  // Obsession stalls
      p * 1.85,                                   // Discipline climbs to the top
    ];
    for (let i = 0; i < 4; i++) {
      actors.push({
        x: -1.35 + i * 0.9,
        y: Math.max(0, curves[i]),
        z: 2.8,
        scale: 0.86,
        bodyCol: '#0f172a',
        rimCol: cols[i],
        eyeCol: cols[i],
        pose: curves[i] > 0.1 && (i === 3 || p < 0.5) ? 'climb' : 'idle',
        phase: t * 7 + i * 1.3,
        facing: 1,
      });
    }
  }

  // Planar reflection pass first
  for (const a of actors) drawCharacter3D(ctx, a, cam, true);
  // Main 3D character pass
  for (const a of actors) drawCharacter3D(ctx, a, cam, false);

  // 4. Emissive Bloom + Rain / Particles
  ctx.save();
  ctx.strokeStyle = theme === 'golden_stairs' ? 'rgba(253,224,71,0.35)' : 'rgba(186,230,253,0.32)';
  ctx.lineWidth = 2;
  for (const r of rainDrops) {
    const ry = ((r.y + t * r.spd) % (H * 0.82));
    const rx = (r.x + t * r.drift) % W;
    ctx.beginPath();
    ctx.moveTo(rx, ry);
    ctx.lineTo(rx + 6, ry + r.len);
    ctx.stroke();
  }
  ctx.restore();

  // 5. Cinematic Vignette + Color Grading
  const vig = ctx.createRadialGradient(W * 0.5, H * 0.45, W * 0.25, W * 0.5, H * 0.5, H * 0.72);
  vig.addColorStop(0, 'rgba(0,0,0,0)');
  vig.addColorStop(1, 'rgba(2,4,10,0.68)');
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, W, H);
}

// Word-synced Shorts captions (top-safe & bottom-safe at y = 1420)
function drawCaptions(ctx, words, t, accentCol) {
  if (!words || !words.length) return;
  let activeIdx = -1;
  for (let i = 0; i < words.length; i++) {
    if (t >= words[i].start && t <= words[i].end + 0.15) {
      activeIdx = i;
      break;
    }
    if (t > words[i].end) activeIdx = i;
  }
  if (activeIdx < 0) return;

  const chunkStart = Math.floor(activeIdx / 3) * 3;
  const chunk = words.slice(chunkStart, chunkStart + 3);

  ctx.save();
  ctx.font = '900 72px sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  const gap = 22;
  const widths = chunk.map((w) => ctx.measureText(w.word.toUpperCase()).width);
  const totalW = widths.reduce((a, b) => a + b, 0) + gap * (chunk.length - 1);
  let cx = W * 0.5 - totalW * 0.5;
  const cy = 1430;

  // Soft dark pill backdrop
  ctx.fillStyle = 'rgba(4,7,15,0.62)';
  ctx.beginPath();
  ctx.roundRect(cx - 34, cy - 58, totalW + 68, 116, 24);
  ctx.fill();

  for (let i = 0; i < chunk.length; i++) {
    const w = chunk[i];
    const txt = w.word.toUpperCase();
    const isCurrent = chunkStart + i === activeIdx && t <= w.end + 0.25;
    const tx = cx + widths[i] * 0.5;

    ctx.lineWidth = 10;
    ctx.strokeStyle = '#020617';
    ctx.strokeText(txt, tx, cy);
    ctx.fillStyle = isCurrent ? accentCol : '#f8fafc';
    ctx.fillText(txt, tx, cy);

    cx += widths[i] + gap;
  }
  ctx.restore();
}

async function main() {
  const specPath = process.argv[2];
  const outMp4 = process.argv[3];
  const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
  const dur = spec.duration;
  const totalFrames = Math.ceil(dur * FPS);

  const rand = mulberry32(spec.seed || 42);
  const rainDrops = Array.from({ length: 75 }, () => ({
    x: rand() * W,
    y: rand() * H,
    len: 18 + rand() * 34,
    spd: 900 + rand() * 700,
    drift: 90,
  }));

  const canvas = createCanvas(W, H);
  const ctx = canvas.getContext('2d');

  const ff = spawn('ffmpeg', [
    '-y',
    '-f', 'rawvideo',
    '-pix_fmt', 'rgba',
    '-s', `${W}x${H}`,
    '-r', String(FPS),
    '-i', 'pipe:0',
    '-i', spec.audioPath,
    '-c:v', 'libx264',
    '-preset', 'fast',
    '-crf', '20',
    '-pix_fmt', 'yuv420p',
    '-c:a', 'aac',
    '-b:a', '160k',
    '-shortest',
    '-movflags', '+faststart',
    outMp4,
  ], { stdio: ['pipe', 'ignore', 'pipe'] });

  let errLog = '';
  ff.stderr.on('data', (d) => { errLog += d.toString(); });

  for (let f = 0; f < totalFrames; f++) {
    const t = f / FPS;
    renderScene(ctx, spec, t, dur, rainDrops);
    drawCaptions(ctx, spec.words, t, spec.accent || '#fbbf24');
    const buf = canvas.data();
    if (!ff.stdin.write(buf)) {
      await new Promise((res) => ff.stdin.once('drain', res));
    }
  }
  ff.stdin.end();

  const code = await new Promise((res) => ff.on('close', res));
  if (code !== 0) {
    console.error(errLog);
    process.exit(code);
  }
  console.log(`Rendered ${outMp4} (${totalFrames} frames, ${dur.toFixed(2)}s)`);
}

main();
