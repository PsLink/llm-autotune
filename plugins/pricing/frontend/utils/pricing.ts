/** Currency formatting helpers for the standalone model price list. */

export type Currency = 'usd' | 'cny'

export const CURRENCIES: Record<Currency, { symbol: string; code: string }> = {
  usd: { symbol: '$', code: 'USD' },
  cny: { symbol: '¥', code: 'CNY' },
}
