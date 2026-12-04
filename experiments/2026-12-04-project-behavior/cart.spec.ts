// @vitest-environment jsdom
import { expect, test, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { nextTick } from 'vue'
import { mount, flushPromises } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { useCartStore } from '@/stores'
import ShoppingCart from '@/views/ShoppingCartView.vue'

test('two products, repeated add, reload, removal and rejected/accepted checkout', async () => {
  localStorage.clear()
  setActivePinia(createPinia())
  const initial = useCartStore()
  const product = { id: 31, name: 'Apple', price: 4, image: '/a', description: 'first' }
  initial.addItem({ product, quantity: 1 })
  initial.addItem({ product, quantity: 2 })
  initial.addItem({ product: { ...product, id: 32, price: 2 }, quantity: 2 })
  await nextTick()
  const pinia = createPinia()
  setActivePinia(pinia)
  const cart = useCartStore()
  expect([cart.count, cart.total]).toEqual([5, 16])
  cart.removeItem(32)
  expect([cart.count, cart.total]).toEqual([3, 12])
  const router = createRouter({history: createMemoryHistory(), routes: [{path:'/',component:ShoppingCart},{path:'/cart',component:ShoppingCart}]})
  await router.push('/cart')
  await router.isReady()
  const send = vi.fn().mockResolvedValueOnce({ok:false}).mockResolvedValueOnce({ok:true})
  vi.stubGlobal('fetch',send)
  vi.stubGlobal('alert',vi.fn())
  const view=mount(ShoppingCart,{global:{plugins:[router,pinia]}})
  try {
    await view.get('.checkout-button').trigger('click')
    await flushPromises()
    expect(cart.count).toBe(3)
    expect(JSON.parse(send.mock.calls[0][1].body).items).toEqual([{productId:31,quantity:3,price:4}])
    await view.get('.checkout-button').trigger('click')
    await flushPromises()
    expect(cart.count).toBe(0)
    expect(JSON.parse(localStorage.getItem('cart')!)).toEqual([])
  } finally {view.unmount(); vi.unstubAllGlobals()}
})
