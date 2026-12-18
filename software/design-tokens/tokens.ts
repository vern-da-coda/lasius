/**
 * Lasius HyperBionic Design Tokens (TypeScript)
 * Use for WebGL / Three.js materials, canvases, and Vue state logic.
 */

export const lasiusColors = {
  // Void & Surfaces
  void: 0x0a0b0f,
  panel: 0x12141c,
  surface: 0x191c28,
  elevated: 0x222636,

  // Accents
  cyanPrimary: 0x0ea5e9,
  cyanGlow: 0x38bdf8,
  cyanBright: 0x7dd3fc,

  amberPrimary: 0xf59e0b,
  amberGlow: 0xfbbf24,

  greenLive: 0x10b981,
  greenGlow: 0x34d399,

  redAlert: 0xef4444,

  // Hardware Target Materials
  carbonTwill: 0x14151a,
  titaniumGrey: 0x4a4d59,
  matteBlack: 0x111215,
  brassRuthex: 0xd4af37,
  stainlessSteel: 0xd8d8d8,
  translucentSmoke: 0x2b313d,
} as const;

export const lasiusCSSVars = {
  void: "var(--lasius-void)",
  panel: "var(--lasius-panel)",
  surface: "var(--lasius-surface)",
  elevated: "var(--lasius-elevated)",
  cyanPrimary: "var(--lasius-cyan-primary)",
  cyanGlow: "var(--lasius-cyan-glow)",
  amberPrimary: "var(--lasius-amber-primary)",
  greenLive: "var(--lasius-green-live)",
  textPure: "var(--lasius-text-pure)",
  textMed: "var(--lasius-text-med)",
} as const;
