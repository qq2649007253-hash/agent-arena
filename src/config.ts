export const GAME = {
  world: { width: 2400, height: 1600 },
  player: { speed: 270, maxHp: 100, radius: 18, fireRate: 0.48, damage: 26, bulletSpeed: 680 },
  wave: { duration: 26, bossEvery: 3, baseSpawnRate: 1.05, spawnAcceleration: 0.08 },
  xp: { baseToLevel: 30, growth: 1.28 },
} as const;

export const ENEMIES = {
  bug: { name: '故障体', color: '#ff5470', hp: 36, speed: 92, damage: 12, radius: 15, xp: 8 },
  crawler: { name: '爬虫', color: '#ffb547', hp: 68, speed: 64, damage: 17, radius: 21, xp: 14 },
  phantom: { name: '幻影进程', color: '#a875ff', hp: 27, speed: 145, damage: 9, radius: 12, xp: 10 },
  boss: { name: '失控主机', color: '#ff3d9a', hp: 680, speed: 48, damage: 28, radius: 52, xp: 120 },
} as const;

export type UpgradeId = 'damage' | 'fireRate' | 'speed' | 'maxHp' | 'multiShot' | 'pierce' | 'magnet' | 'heal';
export const UPGRADES: Record<UpgradeId, { title: string; desc: string; icon: string; max: number }> = {
  damage: { title: '模型强化', desc: '攻击伤害 +25%', icon: 'ph-diamond', max: 6 },
  fireRate: { title: '并发推理', desc: '攻击间隔 -14%', icon: 'ph-lightning', max: 6 },
  speed: { title: '低延迟链路', desc: '移动速度 +12%', icon: 'ph-fast-forward', max: 5 },
  maxHp: { title: '上下文扩容', desc: '生命上限 +25，并恢复 25', icon: 'ph-brackets-square', max: 5 },
  multiShot: { title: '多 Agent 协作', desc: '额外发射 1 枚子弹', icon: 'ph-share-network', max: 3 },
  pierce: { title: '深度检索', desc: '子弹穿透 +1', icon: 'ph-crosshair', max: 3 },
  magnet: { title: '向量召回', desc: '经验拾取范围 +45%', icon: 'ph-magnet', max: 5 },
  heal: { title: '自动修复', desc: '立即恢复 35 生命', icon: 'ph-first-aid', max: 99 },
};
