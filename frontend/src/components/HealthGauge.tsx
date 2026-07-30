interface HealthGaugeProps {
  score: number
}

function scoreColor(score: number): string {
  if (score >= 75) return '#16a34a'
  if (score >= 50) return '#d97706'
  return '#dc2626'
}

export function HealthGauge({ score }: HealthGaugeProps) {
  const clamped = Math.max(0, Math.min(100, score))
  const radius  = 36
  const circ    = 2 * Math.PI * radius
  const dash    = (clamped / 100) * circ
  const color   = scoreColor(clamped)

  return (
    <div className="flex flex-col items-center gap-1">
      <svg width="96" height="96" viewBox="0 0 96 96">
        <circle cx="48" cy="48" r={radius} fill="none" stroke="#e4e7ed" strokeWidth="8" />
        <circle
          cx="48" cy="48" r={radius} fill="none"
          stroke={color} strokeWidth="8"
          strokeDasharray={`${dash} ${circ - dash}`}
          strokeDashoffset={circ / 4}
          strokeLinecap="round"
          style={{ transition: 'stroke-dasharray 0.5s ease' }}
        />
        <text x="48" y="53" textAnchor="middle" fontSize="18" fontWeight="700" fill={color}
          fontFamily="JetBrains Mono, Consolas, monospace">
          {clamped.toFixed(0)}
        </text>
      </svg>
      <span className="text-xs text-gray-500 font-medium uppercase tracking-wide">Health Score</span>
    </div>
  )
}
