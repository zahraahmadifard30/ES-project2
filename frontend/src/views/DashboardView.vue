<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import {
  fetchFavorites,
  fetchLibrary,
  fetchOrders,
  fetchWallet,
  topUp,
  type LibraryItem,
  type Order,
  type Wallet,
} from '@/api/account'
import type { ApiBook } from '@/api/catalog'
import { ApiError } from '@/api/client'
import BookCard from '@/components/book/BookCard.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import PanelShell from '@/components/layout/PanelShell.vue'
import ThemeToggle from '@/components/ui/ThemeToggle.vue'
import { useAuthStore } from '@/stores/auth'
import { formatDate, formatNumber, formatPrice } from '@/utils/format'

type SectionId = 'overview' | 'library' | 'favorites' | 'wallet' | 'orders' | 'profile'

/** One outline icon per panel section (24px grid, stroked). */
const sectionIcons: Record<SectionId, string> = {
  overview: 'M4 4h6v6H4zM14 4h6v6h-6zM14 14h6v6h-6zM4 14h6v6H4z',
  library:
    'M12 7v14M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z',
  favorites:
    'M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1.1 1L12 21l7.7-7.6 1.1-1a5.5 5.5 0 0 0 0-7.8z',
  wallet:
    'M19 7V5a2 2 0 0 0-2-2H5a2 2 0 0 0 0 4h14a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5M16 12h.01',
  orders: 'M6 2h12v20l-3-2-3 2-3-2-3 2zM9 7h6M9 11h6M9 15h4',
  profile: 'M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8',
}

const homeIcon = 'M3 10.5 12 3l9 7.5M5 9.5V20a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9.5'

const auth = useAuthStore()
const router = useRouter()
const active = ref<SectionId>('overview')

const library = ref<LibraryItem[]>([])
const favorites = ref<ApiBook[]>([])
const wallet = ref<Wallet>({ balance: 0, transactions: [] })
const orders = ref<Order[]>([])
const isLoading = ref(true)
const loadError = ref('')

const topUpAmount = ref(100000)
const topUpBusy = ref(false)
const topUpNotice = ref('')

const reading = computed(() =>
  library.value.filter((item) => item.progress > 0 && item.progress < 100),
)
const completed = computed(() => library.value.filter((item) => item.progress === 100))

const displayName = computed(() => auth.user?.fullName ?? 'کاربر کتابخانه')
const displayEmail = computed(() => auth.user?.email ?? '')

const panelUser = computed(() => ({
  name: displayName.value,
  role: 'کاربر کتابخانه',
  initial: displayName.value.trim().charAt(0) || 'ک',
}))

interface NavEntry {
  id: string
  label: string
  icon: string
  badge?: string | null
  to?: string
  /** RBAC permission that reveals the entry (FEAT-027). */
  permission?: string
}

/** Drop the entries the account's roles do not grant (the API enforces too). */
function visibleEntries(items: NavEntry[]) {
  return items
    .filter((item) => !item.permission || auth.can(item.permission))
    .map((item) => ({
      id: item.id,
      label: item.label,
      icon: item.icon,
      badge: item.badge,
      to: item.to,
    }))
}

const navGroups = computed(() => [
  {
    label: 'کتابخانه',
    items: visibleEntries([
      { id: 'overview', label: 'خلاصه', icon: sectionIcons.overview },
      {
        id: 'library',
        label: 'کتابخانه من',
        icon: sectionIcons.library,
        badge: isLoading.value ? null : formatNumber(library.value.length),
        permission: 'library.read',
      },
      {
        id: 'favorites',
        label: 'علاقه‌مندی‌ها',
        icon: sectionIcons.favorites,
        badge: isLoading.value ? null : formatNumber(favorites.value.length),
        permission: 'favorites.manage',
      },
    ]),
  },
  {
    label: 'خرید',
    items: visibleEntries([
      { id: 'wallet', label: 'کیف پول', icon: sectionIcons.wallet, permission: 'wallet.read' },
      {
        id: 'orders',
        label: 'سفارش‌ها',
        icon: sectionIcons.orders,
        badge: isLoading.value ? null : formatNumber(orders.value.length),
        permission: 'orders.create',
      },
    ]),
  },
  {
    label: 'حساب',
    items: visibleEntries([
      {
        id: 'profile',
        label: 'حساب کاربری',
        icon: sectionIcons.profile,
        permission: 'profile.edit',
      },
      { id: 'site', label: 'بازگشت به سایت', icon: homeIcon, to: '/' },
    ]),
  },
])

function selectSection(id: string) {
  active.value = id as SectionId
}

async function signOut() {
  auth.logout()
  await router.push('/')
}

const stats = computed(() => [
  { label: 'کتاب‌های من', value: formatNumber(library.value.length) },
  { label: 'در حال مطالعه', value: formatNumber(reading.value.length) },
  { label: 'علاقه‌مندی‌ها', value: formatNumber(favorites.value.length) },
  { label: 'موجودی کیف پول', value: formatPrice(wallet.value.balance) },
])

const orderStatusLabel: Record<Order['status'], string> = {
  paid: 'پرداخت شده',
  pending: 'در انتظار پرداخت',
}

async function load() {
  isLoading.value = true
  loadError.value = ''
  try {
    const [items, favoriteBooks, walletData, orderList] = await Promise.all([
      fetchLibrary(),
      fetchFavorites(),
      fetchWallet(),
      fetchOrders(),
    ])
    library.value = items
    favorites.value = favoriteBooks
    wallet.value = walletData
    orders.value = orderList
  } catch (cause) {
    loadError.value =
      cause instanceof ApiError ? cause.message : 'اطلاعات حساب بارگذاری نشد.'
  } finally {
    isLoading.value = false
  }
}

async function chargeWallet() {
  topUpBusy.value = true
  topUpNotice.value = ''
  try {
    wallet.value = await topUp(topUpAmount.value)
    topUpNotice.value = 'کیف پول شارژ شد.'
  } catch (cause) {
    topUpNotice.value =
      cause instanceof ApiError ? cause.message : 'شارژ کیف پول انجام نشد.'
  } finally {
    topUpBusy.value = false
  }
}

onMounted(load)

function percent(progress: number): string {
  return `${formatNumber(progress)}٪`
}

function transactionLabel(amount: number): string {
  return `${amount > 0 ? '+' : '−'}${formatPrice(Math.abs(amount))}`
}
</script>

<template>
  <div class="app-shell">
    <AppHeader />

    <div class="console">
      <PanelShell
        panel-label="پنل کاربری"
        title="کتابخانه دیجیتال"
        subtitle="پنل کاربری"
        nav-label="منوی داشبورد"
        :groups="navGroups"
        :active="active"
        :user="panelUser"
        @select="selectSection"
        @logout="signOut"
      />

      <main class="dash-main">
        <h1>داشبورد من</h1>

        <p v-if="isLoading" class="dash-note">در حال بارگذاری اطلاعات حساب…</p>
        <p v-else-if="loadError" class="form-error" role="alert">{{ loadError }}</p>

        <template v-if="active === 'overview'">
          <h2>خلاصه حساب</h2>

          <div class="stats-grid">
            <div v-for="stat in stats" :key="stat.label" class="stat-card">
              <span class="stat-value">{{ stat.value }}</span>
              <span class="stat-label">{{ stat.label }}</span>
            </div>
          </div>

          <section class="dash-block">
            <h3>ادامه مطالعه</h3>
            <ul v-if="reading.length" class="reading-list">
              <li v-for="item in reading" :key="item.bookId">
                <div class="reading-head">
                  <RouterLink :to="`/books/${item.bookId}`">{{ item.book.title }}</RouterLink>
                  <span class="reading-meta">
                    {{ percent(item.progress) }} — آخرین مطالعه
                    {{ formatDate(item.lastReadAt) }}
                  </span>
                </div>
                <span class="progress-track">
                  <span class="progress-fill" :style="{ width: `${item.progress}%` }"></span>
                </span>
                <RouterLink :to="`/read/${item.bookId}`" class="btn-outline">ادامهٔ مطالعه</RouterLink>
              </li>
            </ul>
            <p v-else class="dash-note">در حال حاضر کتابی برای ادامه دادن ندارید.</p>
          </section>

          <section class="dash-block">
            <h3>آخرین سفارش</h3>
            <p v-if="orders.length" class="dash-note">
              سفارش {{ orders[0].code }} — {{ orderStatusLabel[orders[0].status] }}
            </p>
            <p v-else class="dash-note">هنوز سفارشی ثبت نکرده‌اید.</p>
          </section>
        </template>

        <template v-else-if="active === 'library'">
          <h2>کتابخانه من</h2>
          <p class="dash-note">
            {{ formatNumber(library.length) }} کتاب در کتابخانهٔ شما —
            {{ formatNumber(completed.length) }} کتاب کامل خوانده شده است.
          </p>

          <ul v-if="library.length" class="library-list">
            <li v-for="item in library" :key="item.bookId" class="library-item">
              <div class="reading-head">
                <RouterLink :to="`/books/${item.bookId}`">{{ item.book.title }}</RouterLink>
                <span class="reading-meta">{{ percent(item.progress) }}</span>
              </div>
              <span class="progress-track">
                <span class="progress-fill" :style="{ width: `${item.progress}%` }"></span>
              </span>
              <span class="reading-meta">
                {{ item.book.author }} — آخرین مطالعه {{ formatDate(item.lastReadAt) }}
              </span>
              <RouterLink :to="`/read/${item.bookId}`" class="btn-outline">مطالعه</RouterLink>
            </li>
          </ul>
          <p v-else class="empty-state">
            هنوز کتابی نخریده‌اید. از <RouterLink to="/search" class="link">کتابخانه</RouterLink>
            یکی انتخاب کنید.
          </p>
        </template>

        <template v-else-if="active === 'favorites'">
          <h2>علاقه‌مندی‌ها</h2>
          <p class="dash-note">
            {{ formatNumber(favorites.length) }} کتاب را نشان کرده‌اید.
          </p>

          <div v-if="favorites.length" class="book-grid">
            <BookCard v-for="book in favorites" :key="book.id" :book="book" />
          </div>
          <p v-else class="empty-state">هنوز کتابی را نشان نکرده‌اید.</p>
        </template>

        <template v-else-if="active === 'wallet'">
          <h2>کیف پول</h2>

          <div class="wallet-card">
            <span>موجودی فعلی</span>
            <strong>{{ formatPrice(wallet.balance) }}</strong>

            <form class="wallet-form" aria-label="شارژ کیف پول" @submit.prevent="chargeWallet">
              <label for="topup-amount">مبلغ شارژ (تومان)</label>
              <input
                id="topup-amount"
                v-model.number="topUpAmount"
                type="number"
                min="10000"
                step="10000"
                inputmode="numeric"
              />
              <button type="submit" class="btn-primary" :disabled="topUpBusy">
                {{ topUpBusy ? 'در حال شارژ…' : 'شارژ کیف پول' }}
              </button>
            </form>
            <p v-if="topUpNotice" class="notice" role="status" aria-live="polite">
              {{ topUpNotice }}
            </p>
          </div>

          <table class="dash-table">
            <caption class="sr-only">تاریخچهٔ تراکنش‌ها</caption>
            <thead>
              <tr>
                <th scope="col">عنوان</th>
                <th scope="col">تاریخ</th>
                <th scope="col">مبلغ</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="transaction in wallet.transactions" :key="transaction.id">
                <td>{{ transaction.title }}</td>
                <td>{{ formatDate(transaction.createdAt) }}</td>
                <td :class="transaction.amount > 0 ? 'amount-in' : 'amount-out'">
                  {{ transactionLabel(transaction.amount) }}
                </td>
              </tr>
            </tbody>
          </table>
        </template>

        <template v-else-if="active === 'orders'">
          <h2>سفارش‌ها</h2>

          <table v-if="orders.length" class="dash-table">
            <caption class="sr-only">سفارش‌های شما</caption>
            <thead>
              <tr>
                <th scope="col">شناسه</th>
                <th scope="col">تاریخ</th>
                <th scope="col">کتاب‌ها</th>
                <th scope="col">مبلغ</th>
                <th scope="col">وضعیت</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="order in orders" :key="order.id">
                <td>{{ order.code }}</td>
                <td>{{ formatDate(order.createdAt) }}</td>
                <td>{{ formatNumber(order.bookIds.length) }}</td>
                <td>{{ formatPrice(order.total) }}</td>
                <td>
                  <span
                    class="badge"
                    :class="order.status === 'paid' ? 'badge-paid' : 'badge-pending'"
                  >
                    {{ orderStatusLabel[order.status] }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
          <p v-else class="empty-state">هنوز سفارشی ثبت نکرده‌اید.</p>
        </template>

        <template v-else>
          <h2>حساب کاربری</h2>

          <section class="dash-block">
            <dl class="profile-list">
              <div>
                <dt>نام</dt>
                <dd>{{ displayName }}</dd>
              </div>
              <div>
                <dt>ایمیل</dt>
                <dd>{{ displayEmail }}</dd>
              </div>
              <div>
                <dt>تلفن</dt>
                <dd>—</dd>
              </div>
              <div>
                <dt>عضویت از</dt>
                <dd>{{ formatDate(auth.user?.createdAt) }}</dd>
              </div>
            </dl>
          </section>

          <section class="dash-block">
            <h3>ظاهر سایت</h3>
            <div class="profile-theme">
              <p>بین تم روشن و تاریک جابه‌جا شوید.</p>
              <ThemeToggle />
            </div>
          </section>
        </template>
      </main>
    </div>

    <AppFooter />
  </div>
</template>
