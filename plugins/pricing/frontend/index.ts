/** The pricing plugin's standalone frontend: the model price list.
 *
 *  Hub track-page revenue slots (`TrackPricingTab`, `WinnerRevenue`,
 *  `HubRevenueTab`) live in the standalone Baseline Hub client as an optional
 *  feature (`HUB_PRICING_ENABLED=true`).
 *
 *  The backend half is the `autotune_pricing` package.
 */
import type { FrontendPlugin } from '@/plugins/api'

import en from './messages/en'
import zh from './messages/zh'

const plugin: FrontendPlugin = {
  name: 'pricing',
  routes: [{ path: '/model-prices', component: () => import('./views/ModelPricingView.vue') }],
  nav: [{ path: '/model-prices', label: 'nav.modelPricing', group: 'top', order: 40 }],
  messages: { en, zh },
}

export default plugin
