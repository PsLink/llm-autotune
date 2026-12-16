/** The pricing plugin's standalone model price list API shapes. */

/** List price per 1M tokens in one currency. */
export interface CurrencyPrices {
  input: number
  cached_input: number
  output: number
}

/** One model's list price, shared by every track that serves it. */
export interface ModelPrice {
  id: number
  model_key: string
  display_name: string
  provider: string
  aliases: string[]
  usd: CurrencyPrices | null
  cny: CurrencyPrices | null
  cache_hit_percent: number
  display: 'usd' | 'cny' | 'both'
  source: string
  notes: string
  seeded: boolean
  created_at: string | null
  updated_at: string | null
  used_by: string[]
}
