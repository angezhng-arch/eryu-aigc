'use client';

import React from 'react';
import {
  X,
  ShieldCheck,
  AlertTriangle,
  XCircle,
  Clock,
  Coins,
  CheckCircle2,
  RefreshCw,
} from 'lucide-react';
import clsx from 'clsx';
import type { QcReport, SessionCost } from '@/lib/workflowApi';

interface GovernanceDrawerProps {
  open: boolean;
  activeTab: 'qc' | 'cost';
  onTabChange: (tab: 'qc' | 'cost') => void;
  onClose: () => void;
  qcReport: QcReport | null;
  sessionCost: SessionCost | null;
  loading?: boolean;
  onRefresh?: () => void;
}

const STATUS_META = {
  pass: {
    label: '通过',
    icon: CheckCircle2,
    badge: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    iconColor: 'text-emerald-600',
  },
  warning: {
    label: '建议优化',
    icon: AlertTriangle,
    badge: 'bg-amber-50 text-amber-700 border-amber-200',
    iconColor: 'text-amber-600',
  },
  fail: {
    label: '红线拦截',
    icon: XCircle,
    badge: 'bg-rose-50 text-rose-700 border-rose-200',
    iconColor: 'text-rose-600',
  },
  pending: {
    label: '待执行',
    icon: Clock,
    badge: 'bg-gray-50 text-gray-500 border-gray-200',
    iconColor: 'text-gray-400',
  },
} as const;

export default function GovernanceDrawer({
  open,
  activeTab,
  onTabChange,
  onClose,
  qcReport,
  sessionCost,
  loading,
  onRefresh,
}: GovernanceDrawerProps) {
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/25 backdrop-blur-[1px]">
      <div className="absolute inset-0" onClick={onClose} />
      <aside className="relative z-10 flex h-full w-full max-w-xl flex-col bg-white shadow-2xl border-l border-gray-200">
        {/* 头部 */}
        <div className="flex items-center justify-between border-b border-gray-100 px-5 py-4">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-5 w-5 text-teal-600" />
            <div>
              <h2 className="text-sm font-bold text-gray-900">治理中心 · 合规质检与成本核算</h2>
              <p className="text-[11px] text-gray-500">防诈合规红线、适老化表达、VLM 资产质检与单次花费透明追踪</p>
            </div>
          </div>
          <div className="flex items-center gap-1.5">
            {onRefresh && (
              <button
                onClick={onRefresh}
                className="rounded-lg p-1.5 text-gray-400 hover:bg-gray-100 hover:text-gray-600 transition-colors"
                title="重新核算"
              >
                <RefreshCw className={clsx('h-4 w-4', loading && 'animate-spin')} />
              </button>
            )}
            <button
              onClick={onClose}
              className="rounded-lg p-1.5 text-gray-400 hover:bg-gray-100 hover:text-gray-600 transition-colors"
              aria-label="关闭"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* Tab 切换 */}
        <div className="flex gap-2 border-b border-gray-100 bg-gray-50/70 px-5 py-2.5">
          <button
            onClick={() => onTabChange('qc')}
            className={clsx(
              'flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition-all',
              activeTab === 'qc'
                ? 'bg-white text-teal-700 shadow-sm ring-1 ring-gray-200'
                : 'text-gray-500 hover:text-gray-700'
            )}
          >
            <ShieldCheck className="h-3.5 w-3.5" />
            合规与 VLM 质检报告
            {qcReport && (
              <span className="ml-1 rounded-full bg-teal-50 px-1.5 py-0.5 text-[10px] font-bold text-teal-700">
                {qcReport.score} 分
              </span>
            )}
          </button>
          <button
            onClick={() => onTabChange('cost')}
            className={clsx(
              'flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition-all',
              activeTab === 'cost'
                ? 'bg-white text-amber-700 shadow-sm ring-1 ring-gray-200'
                : 'text-gray-500 hover:text-gray-700'
            )}
          >
            <Coins className="h-3.5 w-3.5" />
            成本核算
            {sessionCost && (
              <span className="ml-1 rounded-full bg-amber-50 px-1.5 py-0.5 text-[10px] font-bold text-amber-700">
                ¥{sessionCost.actual_billed_cny.toFixed(2)}
              </span>
            )}
          </button>
        </div>

        {/* 主体内容 */}
        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          {activeTab === 'qc' ? (
            qcReport ? (
              <>
                {/* 总分概览卡 */}
                <div
                  className={clsx(
                    'rounded-2xl border p-4',
                    qcReport.status === 'pass' && 'border-emerald-200 bg-emerald-50/60',
                    qcReport.status === 'warning' && 'border-amber-200 bg-amber-50/60',
                    qcReport.status === 'fail' && 'border-rose-200 bg-rose-50/60'
                  )}
                >
                  <div className="flex items-center justify-between gap-4">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-semibold text-gray-600">综合审查结论</span>
                        <span
                          className={clsx(
                            'rounded-full border px-2 py-0.5 text-[11px] font-semibold',
                            STATUS_META[qcReport.status].badge
                          )}
                        >
                          {STATUS_META[qcReport.status].label}
                        </span>
                        {qcReport.is_demo && (
                          <span className="rounded-full bg-teal-600 px-2 py-0.5 text-[10px] font-medium text-white">
                            免 Key 演示会话
                          </span>
                        )}
                      </div>
                      <p className="mt-1.5 text-xs leading-relaxed text-gray-700">{qcReport.summary}</p>
                    </div>
                    <div className="flex h-14 w-14 flex-shrink-0 flex-col items-center justify-center rounded-2xl bg-white shadow-sm ring-1 ring-gray-200">
                      <span className="text-lg font-extrabold text-gray-900">{qcReport.score}</span>
                      <span className="text-[10px] text-gray-400">总分</span>
                    </div>
                  </div>

                  {/* 阶段资产覆盖率 */}
                  {qcReport.stage_coverage && (
                    <div className="mt-3 grid grid-cols-4 gap-2 border-t border-black/5 pt-3 text-center">
                      <div className="rounded-lg bg-white/80 px-2 py-1.5">
                        <div className="text-[10px] text-gray-400">角色 / 场景</div>
                        <div className="text-xs font-bold text-gray-800">
                          {qcReport.stage_coverage.characters_ready}/{qcReport.stage_coverage.characters_total} ·{' '}
                          {qcReport.stage_coverage.settings_ready}/{qcReport.stage_coverage.settings_total}
                        </div>
                      </div>
                      <div className="rounded-lg bg-white/80 px-2 py-1.5">
                        <div className="text-[10px] text-gray-400">分镜片段</div>
                        <div className="text-xs font-bold text-gray-800">
                          {qcReport.stage_coverage.segments_total} 段
                        </div>
                      </div>
                      <div className="rounded-lg bg-white/80 px-2 py-1.5">
                        <div className="text-[10px] text-gray-400">首帧参考图</div>
                        <div className="text-xs font-bold text-gray-800">
                          {qcReport.stage_coverage.references_ready}/{qcReport.stage_coverage.references_total}
                        </div>
                      </div>
                      <div className="rounded-lg bg-white/80 px-2 py-1.5">
                        <div className="text-[10px] text-gray-400">视频 / 成片</div>
                        <div className="text-xs font-bold text-gray-800">
                          {qcReport.stage_coverage.clips_ready} 段 · {qcReport.stage_coverage.final_videos} 集
                        </div>
                      </div>
                    </div>
                  )}
                </div>

                {/* 逐项检查明细 */}
                <div className="space-y-2.5">
                  {qcReport.checks.map(item => {
                    const meta = STATUS_META[item.status] || STATUS_META.pending;
                    const Icon = meta.icon;
                    return (
                      <div
                        key={item.id}
                        className="rounded-xl border border-gray-200 bg-white p-3.5 shadow-[0_1px_2px_rgba(0,0,0,0.03)]"
                      >
                        <div className="flex items-start justify-between gap-2">
                          <div className="flex items-center gap-2">
                            <Icon className={clsx('h-4 w-4 flex-shrink-0', meta.iconColor)} />
                            <span className="rounded bg-gray-100 px-1.5 py-0.5 text-[10px] font-medium text-gray-600">
                              {item.category}
                            </span>
                            <h3 className="text-xs font-semibold text-gray-800">{item.title}</h3>
                          </div>
                          <span className={clsx('rounded-full border px-2 py-0.5 text-[10px] font-medium', meta.badge)}>
                            {meta.label}
                          </span>
                        </div>
                        <p className="mt-2 text-xs leading-relaxed text-gray-600">{item.evidence}</p>
                        <p className="mt-1.5 rounded-lg bg-gray-50 px-2.5 py-1.5 text-[11px] text-gray-500">
                          建议：{item.suggestion}
                        </p>
                      </div>
                    );
                  })}
                </div>
              </>
            ) : (
              <div className="py-16 text-center text-xs text-gray-400">正在加载质检报告...</div>
            )
          ) : sessionCost ? (
            <>
              <div className="rounded-2xl border border-amber-200 bg-amber-50/50 p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-xs font-medium text-amber-800">
                      {sessionCost.is_demo ? '演示模式实际 API 扣费' : '当前会话累计估算花费'}
                    </div>
                    <div className="mt-1 flex items-baseline gap-2">
                      <span className="text-2xl font-extrabold text-gray-900">
                        ¥{sessionCost.actual_billed_cny.toFixed(2)}
                      </span>
                      {sessionCost.is_demo && (
                        <span className="text-xs text-gray-500">
                          （真实调用同等规模约 ¥{sessionCost.estimated_equivalent_cny.toFixed(2)}）
                        </span>
                      )}
                    </div>
                  </div>
                  <Coins className="h-9 w-9 text-amber-500/80" />
                </div>
                <p className="mt-2 text-[11px] leading-relaxed text-amber-900/80">{sessionCost.note}</p>
              </div>

              <div className="overflow-hidden rounded-xl border border-gray-200">
                <table className="w-full text-left text-xs">
                  <thead className="bg-gray-50 text-[11px] text-gray-500">
                    <tr>
                      <th className="px-3 py-2 font-medium">阶段</th>
                      <th className="px-3 py-2 font-medium">模型 / 用量</th>
                      <th className="px-3 py-2 text-right font-medium">参考费用</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100">
                    {sessionCost.stages.map(row => (
                      <tr key={row.stage} className="bg-white">
                        <td className="px-3 py-2.5 font-medium text-gray-800">{row.label}</td>
                        <td className="px-3 py-2.5 text-gray-500">
                          <div className="font-mono text-[11px] text-gray-700">{row.model}</div>
                          <div className="text-[11px] text-gray-400">{row.units}</div>
                        </td>
                        <td className="px-3 py-2.5 text-right font-semibold text-gray-800">
                          ¥{row.cost_cny.toFixed(2)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          ) : (
            <div className="py-16 text-center text-xs text-gray-400">正在核算会话花费...</div>
          )}
        </div>
      </aside>
    </div>
  );
}
