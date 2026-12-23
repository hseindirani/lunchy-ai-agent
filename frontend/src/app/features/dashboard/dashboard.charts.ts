import type { EChartsOption } from 'echarts';

import {
  DailyRevenue,
  ProductPerformance,
  ProductRanking,
  ProcurementSummary,
} from '../../core/models/dashboard.models';

const COLORS = {
  caramel: '#d4ae85',
  caramelDark: '#b88e64',
  olive: '#727d50',
  text: '#252722',
  muted: '#77766e',
  grid: '#eee9e2',
  warning: '#c49a50',
  success: '#438064',
  danger: '#b94a48',
};

const FONT = 'Inter Variable, sans-serif';

const numberFormatter = new Intl.NumberFormat('en-DK');

const currencyFormatter = new Intl.NumberFormat('en-DK', {
  style: 'currency',
  currency: 'DKK',
  maximumFractionDigits: 2,
});

function formatDate(value: string): string {
  return new Intl.DateTimeFormat('en-GB', {
    day: 'numeric',
    month: 'short',
    timeZone: 'UTC',
  }).format(new Date(`${value}T00:00:00Z`));
}

const baseOptions: EChartsOption = {
  animationDuration: 450,
  textStyle: {
    fontFamily: FONT,
    color: COLORS.text,
  },
  tooltip: {
    backgroundColor: '#ffffff',
    borderColor: '#e7e1d8',
    borderWidth: 1,
    padding: 12,
    textStyle: {
      fontFamily: FONT,
      color: COLORS.text,
      fontSize: 12,
    },
  },
};

export function createRevenueChart(
  data: DailyRevenue[],
): EChartsOption {
  return {
    ...baseOptions,

    color: [COLORS.caramelDark],

    grid: {
      top: 24,
      left: 58,
      right: 24,
      bottom: 38,
    },

    tooltip: {
      ...baseOptions.tooltip,
      trigger: 'axis',
      valueFormatter: value =>
        currencyFormatter.format(Number(value)),
    },

    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: data.map(item => formatDate(item.date)),
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: COLORS.muted,
        fontSize: 11,
        hideOverlap: true,
      },
    },

    yAxis: {
      type: 'value',
      min: 0,
      axisLabel: {
        color: COLORS.muted,
        fontSize: 11,
        formatter: (value: number) =>
          value >= 1000
            ? `${Number((value / 1000).toFixed(1))}k`
            : String(value),
      },
      splitLine: {
        lineStyle: {
          color: COLORS.grid,
          type: 'dashed',
        },
      },
    },

    series: [
      {
        name: 'Revenue',
        type: 'line',
        data: data.map(item => Number(item.revenue)),
        smooth: 0.25,
        symbol: 'circle',
        symbolSize: 6,
        showSymbol: data.length <= 14,
        lineStyle: {
          width: 3,
          color: COLORS.caramelDark,
        },
        itemStyle: {
          color: COLORS.caramelDark,
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: 'rgba(212,174,133,0.40)',
              },
              {
                offset: 1,
                color: 'rgba(212,174,133,0.02)',
              },
            ],
          },
        },
      },
    ],
  };
}

export function createTransactionsChart(
  data: DailyRevenue[],
): EChartsOption {
  return {
    ...baseOptions,

    grid: {
      top: 24,
      left: 42,
      right: 18,
      bottom: 38,
    },

    tooltip: {
      ...baseOptions.tooltip,
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      valueFormatter: value =>
        numberFormatter.format(Number(value)),
    },

    xAxis: {
      type: 'category',
      data: data.map(item => formatDate(item.date)),
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: COLORS.muted,
        fontSize: 11,
        hideOverlap: true,
      },
    },

    yAxis: {
      type: 'value',
      min: 0,
      minInterval: 1,
      axisLabel: {
        color: COLORS.muted,
        fontSize: 11,
      },
      splitLine: {
        lineStyle: {
          color: COLORS.grid,
          type: 'dashed',
        },
      },
    },

    series: [
      {
        name: 'Transactions',
        type: 'bar',
        data: data.map(item => item.transactions),
        barMaxWidth: 30,
        itemStyle: {
          color: COLORS.olive,
          borderRadius: [5, 5, 0, 0],
        },
      },
    ],
  };
}

export function createProductChart(
  products: ProductPerformance[],
  ranking: ProductRanking,
): EChartsOption {
  const items = [...products].reverse();

  return {
    ...baseOptions,

    grid: {
      top: 12,
      left: 110,
      right: 85,
      bottom: 24,
    },

    tooltip: {
      ...baseOptions.tooltip,
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      valueFormatter: value =>
        ranking === 'revenue'
          ? currencyFormatter.format(Number(value))
          : `${numberFormatter.format(Number(value))} items`,
    },

    xAxis: {
      type: 'value',
      min: 0,
      show: false,
    },

    yAxis: {
      type: 'category',
      data: items.map(item => item.name),
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: COLORS.text,
        fontSize: 12,
        width: 100,
        overflow: 'truncate',
      },
    },

    series: [
      {
        name: ranking === 'revenue' ? 'Revenue' : 'Items sold',
        type: 'bar',

        data: items.map(item =>
          ranking === 'revenue'
            ? Number(item.revenue)
            : item.quantity_sold,
        ),

        barMaxWidth: 20,

        itemStyle: {
          color: COLORS.caramel,
          borderRadius: [0, 5, 5, 0],
        },

        label: {
          show: true,
          position: 'right',
          color: COLORS.text,
          fontSize: 11,
          fontWeight: 500,
          formatter: params =>
            ranking === 'revenue'
              ? currencyFormatter.format(Number(params.value))
              : numberFormatter.format(Number(params.value)),
        },
      },
    ],
  };
}

export function createProcurementChart(
  data: ProcurementSummary,
): EChartsOption {
  return {
    ...baseOptions,

    color: [
      COLORS.caramel,
      COLORS.warning,
      COLORS.success,
      COLORS.danger,
    ],

    tooltip: {
      ...baseOptions.tooltip,
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)',
    },

    graphic: [
      {
        type: 'text',
        left: 'center',
        top: '39%',
        style: {
          text: String(data.total_orders),
          fontSize: 30,
          fontWeight: 600,
          fontFamily: FONT,
          fill: COLORS.text,
        },
      },
      {
        type: 'text',
        left: 'center',
        top: '57%',
        style: {
          text: 'Total orders',
          fontSize: 11,
          fontFamily: FONT,
          fill: COLORS.muted,
        },
      },
    ],

    series: [
      {
        name: 'Purchase orders',
        type: 'pie',
        radius: ['65%', '85%'],
        center: ['50%', '50%'],
        avoidLabelOverlap: true,
        stillShowZeroSum: false,

        label: {
          show: false,
        },

        itemStyle: {
          borderColor: '#ffffff',
          borderWidth: 3,
          borderRadius: 5,
        },

        emphasis: {
          scaleSize: 4,
        },

        data: [
          { name: 'Drafts', value: data.draft_count },
          {
            name: 'Awaiting approval',
            value: data.pending_approval_count,
          },
          { name: 'Approved', value: data.approved_count },
          { name: 'Rejected', value: data.rejected_count },
        ],
      },
    ],
  };
}