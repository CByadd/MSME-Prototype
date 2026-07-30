import { LineChart, Line, ResponsiveContainer, Tooltip, YAxis } from 'recharts'

interface SparklineChartProps {
  data:    any[]
  dataKey: string
  color?:  string
  unit?:   string
}

export function SparklineChart({
  data,
  dataKey,
  color = '#3b62d9',
  unit  = '',
}: SparklineChartProps) {
  return (
    <ResponsiveContainer width="100%" height={64}>
      <LineChart data={data} margin={{ top: 4, right: 4, left: 0, bottom: 0 }}>
        <YAxis hide domain={['auto', 'auto']} />
        <Tooltip
          contentStyle={{ fontSize: 11, padding: '2px 8px', borderRadius: 4, border: '1px solid #e4e7ed' }}
          formatter={(v: any) => [`${v ?? '—'}${unit}`, dataKey]}
          labelFormatter={() => ''}
        />
        <Line
          type="monotone"
          dataKey={dataKey}
          stroke={color}
          strokeWidth={1.5}
          dot={false}
          isAnimationActive={false}
        />
      </LineChart>
    </ResponsiveContainer>
  )
}
