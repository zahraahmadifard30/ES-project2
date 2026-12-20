<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import type { ApiBook } from '@/api/catalog'
import {
  createAdminBook,
  deleteAdminBook,
  fetchAdminBooks,
  fetchAdminStats,
  fetchAdminUsers,
  updateAdminBook,
  updateAdminUser,
  type AdminBookInput,
  type AdminRole,
  type AdminStats,
  type AdminUser,
} from '@/api/admin'
import { ApiError } from '@/api/client'
import {
  assignUserRoles,
  createRole,
  deleteRole,
  fetchAuditLog,
  fetchPermissions,
  fetchRoles,
  setRolePermissions,
  type AdminPermission,
  type AuditEntry,
  type RbacRole,
} from '@/api/rbac'
import AppFooter from '@/components/layout/AppFooter.vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import PanelShell from '@/components/layout/PanelShell.vue'
import { categories } from '@/data/books'
import { useAuthStore } from '@/stores/auth'
import { formatDate, formatNumber, formatPrice } from '@/utils/format'

type SectionId = 'overview' | 'books' | 'users' | 'roles' | 'audit'

/** Each console section is gated by the permission the API also enforces. */
const sections: { id: SectionId; label: string; permission: string }[] = [
  { id: 'overview', label: 'نمای کلی', permission: 'stats.read' },
  { id: 'books', label: 'کتاب‌ها', permission: 'books.read' },
  { id: 'users', label: 'کاربران', permission: 'users.read' },
  { id: 'roles', label: 'نقش‌ها و مجوزها', permission: 'roles.read' },
  { id: 'audit', label: 'تاریخچهٔ فعالیت', permission: 'audit.read' },
]

/** One outline icon per console section (24px grid, stroked). */
const sectionIcons: Record<SectionId, string> = {
  overview: 'M4 4h6v6H4zM14 4h6v6h-6zM14 14h6v6h-6zM4 14h6v6H4z',
  books:
    'M12 7v14M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z',
  users:
    'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75',
  roles: 'M12 3 4 6.5v5.6c0 4.6 3.4 7.6 8 8.9 4.6-1.3 8-4.3 8-8.9V6.5zM9 12l2 2 4-4',
  audit: 'M12 8v5l3 2M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18',
}

interface BookForm {
  id: string | null
  title: string
  author: string
  translator: string
  publisher: string
  category: string
  price: number
  discountPercent: string
  description: string
  toc: string
  isNew: boolean
  isBestseller: boolean
  isSpecialOffer: boolean
}

const auth = useAuthStore()
const router = useRouter()
const active = ref<SectionId>('overview')

const stats = ref<AdminStats | null>(null)
const books = ref<ApiBook[]>([])
const users = ref<AdminUser[]>([])
const bookQuery = ref('')

const roles = ref<RbacRole[]>([])
const permissionCatalog = ref<AdminPermission[]>([])
const auditEntries = ref<AuditEntry[]>([])
const rolesLoading = ref(false)
const auditLoading = ref(false)
const assigning = ref<{ id: number; name: string; keys: string[] } | null>(null)
const editingRole = ref<{ id: number; name: string; permissions: string[] } | null>(null)
const roleForm = ref({ key: '', name: '' })

const isLoading = ref(true)
const loadError = ref('')
const notice = ref('')
const actionError = ref('')

const editing = ref<BookForm | null>(null)
const savingBook = ref(false)
const pendingDeleteId = ref<string | null>(null)

const adminName = computed(() => auth.user?.fullName ?? 'مدیر سایت')
const adminInitial = computed(() => adminName.value.trim().charAt(0) || 'م')

function badgeCount(id: SectionId): string | null {
  if (!stats.value) return null
  if (id === 'books') return formatNumber(stats.value.totalBooks)
  if (id === 'users') return formatNumber(stats.value.totalUsers)
  return null
}

async function signOut() {
  auth.logout()
  await router.push('/login')
}

const panelUser = computed(() => ({
  name: adminName.value,
  role: 'مدیر سایت',
  initial: adminInitial.value,
}))

const accountIcons = {
  panel: 'M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8',
  site: 'M3 10.5 12 3l9 7.5M5 9.5V20a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9.5',
}

const navGroups = computed(() => [
  {
    label: 'مدیریت کتابخانه',
    items: visibleSections.value.map((section) => ({
      id: section.id,
      label: section.label,
      icon: sectionIcons[section.id],
      badge: badgeCount(section.id),
    })),
  },
  {
    label: 'حساب',
    items: [
      { id: 'panel', label: 'پنل من', icon: accountIcons.panel, to: '/dashboard' },
      { id: 'site', label: 'بازگشت به سایت', icon: accountIcons.site, to: '/' },
    ],
  },
])

async function selectSection(id: string) {
  active.value = id as SectionId
  actionError.value = ''
  if (id === 'roles' && !roles.value.length) await loadRbac()
  if (id === 'audit') await loadAudit()
}

const statCards = computed(() => {
  const data = stats.value
  if (!data) return []
  return [
    { label: 'کتاب‌ها', value: formatNumber(data.totalBooks) },
    { label: 'کاربران', value: formatNumber(data.totalUsers) },
    { label: 'سفارش‌ها', value: formatNumber(data.totalOrders) },
    { label: 'درآمد', value: `${formatNumber(data.revenue)} تومان` },
    { label: 'کتاب فروخته‌شده', value: formatNumber(data.totalLibraryItems) },
  ]
})

const statusLabel: Record<string, string> = {
  paid: 'پرداخت شده',
  pending: 'در انتظار پرداخت',
}

const roleLabel: Record<AdminRole, string> = {
  user: 'کاربر',
  publisher: 'ناشر',
  admin: 'مدیر',
}

const roleOptions: AdminRole[] = ['user', 'publisher', 'admin']

const actionLabel: Record<string, string> = {
  'role.created': 'ایجاد نقش',
  'role.updated': 'ویرایش نقش',
  'role.deleted': 'حذف نقش',
  'role.permissions.updated': 'تغییر مجوزهای نقش',
  'user.roles.updated': 'تغییر نقش کاربر',
  'user.updated': 'ویرایش کاربر',
  'book.created': 'افزودن کتاب',
  'book.updated': 'ویرایش کتاب',
  'book.deleted': 'حذف کتاب',
}

const visibleSections = computed(() => sections.filter((item) => auth.can(item.permission)))

const permissionGroups = computed(() => {
  const groups = new Map<string, AdminPermission[]>()
  for (const permission of permissionCatalog.value) {
    const list = groups.get(permission.group) ?? []
    list.push(permission)
    groups.set(permission.group, list)
  }
  return [...groups.entries()].map(([name, items]) => ({ name, items }))
})

function roleName(key: string): string {
  return roles.value.find((role) => role.key === key)?.name ?? key
}

function errorMessage(cause: unknown, fallback: string): string {
  return cause instanceof ApiError ? cause.message : fallback
}

async function refreshOverview() {
  const [statsData, page] = await Promise.all([
    fetchAdminStats(),
    fetchAdminBooks({ q: bookQuery.value }),
  ])
  stats.value = statsData
  books.value = page.items
}

async function load() {
  isLoading.value = true
  loadError.value = ''
  try {
    const tasks: Promise<void>[] = []
    if (auth.can('stats.read')) {
      tasks.push(
        fetchAdminStats().then((data) => {
          stats.value = data
        }),
      )
    }
    if (auth.can('books.read')) {
      tasks.push(
        fetchAdminBooks().then((page) => {
          books.value = page.items
        }),
      )
    }
    if (auth.can('users.read')) {
      tasks.push(
        fetchAdminUsers().then((list) => {
          users.value = list
        }),
      )
    }
    await Promise.all(tasks)
    if (!visibleSections.value.some((section) => section.id === active.value)) {
      active.value = visibleSections.value[0]?.id ?? 'overview'
    }
  } catch (cause) {
    loadError.value = errorMessage(cause, 'اطلاعات مدیریت بارگذاری نشد.')
  } finally {
    isLoading.value = false
  }
}

async function loadRbac() {
  rolesLoading.value = true
  actionError.value = ''
  try {
    const [roleRows, catalog] = await Promise.all([fetchRoles(), fetchPermissions()])
    roles.value = roleRows
    permissionCatalog.value = catalog
  } catch (cause) {
    actionError.value = errorMessage(cause, 'اطلاعات نقش‌ها بارگذاری نشد.')
  } finally {
    rolesLoading.value = false
  }
}

async function loadAudit() {
  auditLoading.value = true
  actionError.value = ''
  try {
    auditEntries.value = await fetchAuditLog()
  } catch (cause) {
    actionError.value = errorMessage(cause, 'تاریخچهٔ فعالیت بارگذاری نشد.')
  } finally {
    auditLoading.value = false
  }
}

async function saveRole() {
  actionError.value = ''
  notice.value = ''
  try {
    const created = await createRole({
      key: roleForm.value.key.trim(),
      name: roleForm.value.name.trim(),
      permissions: [],
    })
    roles.value = [...roles.value, created]
    roleForm.value = { key: '', name: '' }
    notice.value = `نقش «${created.name}» ساخته شد.`
  } catch (cause) {
    actionError.value = errorMessage(cause, 'ساخت نقش انجام نشد.')
  }
}

function startEditRole(role: RbacRole) {
  actionError.value = ''
  notice.value = ''
  editingRole.value = { id: role.id, name: role.name, permissions: [...role.permissions] }
}

async function saveRolePermissions() {
  const target = editingRole.value
  if (!target) return
  actionError.value = ''
  notice.value = ''
  try {
    const updated = await setRolePermissions(target.id, target.permissions)
    roles.value = roles.value.map((role) => (role.id === updated.id ? updated : role))
    editingRole.value = null
    notice.value = `مجوزهای «${updated.name}» ذخیره شد.`
  } catch (cause) {
    actionError.value = errorMessage(cause, 'ذخیرهٔ مجوزها انجام نشد.')
  }
}

async function removeRole(role: RbacRole) {
  if (!window.confirm(`نقش «${role.name}» حذف شود؟`)) return
  actionError.value = ''
  notice.value = ''
  try {
    await deleteRole(role.id)
    roles.value = roles.value.filter((item) => item.id !== role.id)
    notice.value = `نقش «${role.name}» حذف شد.`
  } catch (cause) {
    actionError.value = errorMessage(cause, 'حذف نقش انجام نشد.')
  }
}

function startAssign(user: AdminUser) {
  actionError.value = ''
  notice.value = ''
  assigning.value = { id: user.id, name: user.fullName, keys: [...user.roles] }
  if (!roles.value.length) void loadRbac()
}

async function saveUserRoles() {
  const target = assigning.value
  if (!target) return
  actionError.value = ''
  notice.value = ''
  try {
    const updated = await assignUserRoles(target.id, target.keys)
    users.value = users.value.map((user) =>
      user.id === updated.id ? { ...user, roles: updated.roles } : user,
    )
    const name = users.value.find((user) => user.id === updated.id)?.fullName ?? target.name
    assigning.value = null
    notice.value = `نقش‌های ${name} ذخیره شد.`
  } catch (cause) {
    actionError.value = errorMessage(cause, 'ذخیرهٔ نقش‌های کاربر انجام نشد.')
  }
}

async function searchBooks() {
  actionError.value = ''
  try {
    books.value = (await fetchAdminBooks({ q: bookQuery.value })).items
  } catch (cause) {
    actionError.value = errorMessage(cause, 'جست‌وجوی کتاب‌ها انجام نشد.')
  }
}

function emptyForm(): BookForm {
  return {
    id: null,
    title: '',
    author: '',
    translator: '',
    publisher: '',
    category: categories[0] ?? 'رمان',
    price: 0,
    discountPercent: '',
    description: '',
    toc: '',
    isNew: false,
    isBestseller: false,
    isSpecialOffer: false,
  }
}

function startCreate() {
  actionError.value = ''
  notice.value = ''
  editing.value = emptyForm()
}

function startEdit(book: ApiBook) {
  actionError.value = ''
  notice.value = ''
  editing.value = {
    id: book.id,
    title: book.title,
    author: book.author,
    translator: book.translator ?? '',
    publisher: book.publisher,
    category: book.category,
    price: book.price,
    discountPercent:
      book.discountPercent === null || book.discountPercent === undefined
        ? ''
        : String(book.discountPercent),
    description: book.description ?? '',
    toc: (book.toc ?? []).join('\n'),
    isNew: Boolean(book.isNew),
    isBestseller: Boolean(book.isBestseller),
    isSpecialOffer: Boolean(book.isSpecialOffer),
  }
}

function cancelEdit() {
  editing.value = null
}

function formPayload(form: BookForm): AdminBookInput {
  const toc = form.toc
    .split(/\n|،|,/)
    .map((chapter) => chapter.trim())
    .filter(Boolean)
  const discount = form.discountPercent.trim()

  return {
    title: form.title.trim(),
    author: form.author.trim(),
    translator: form.translator.trim() || null,
    publisher: form.publisher.trim(),
    category: form.category,
    price: Number(form.price) || 0,
    discountPercent: discount ? Number(discount) : null,
    description: form.description.trim(),
    toc,
    isNew: form.isNew,
    isBestseller: form.isBestseller,
    isSpecialOffer: form.isSpecialOffer,
  }
}

async function saveBook() {
  const form = editing.value
  if (!form) return
  savingBook.value = true
  actionError.value = ''
  notice.value = ''
  try {
    const payload = formPayload(form)
    if (form.id) await updateAdminBook(form.id, payload)
    else await createAdminBook(payload)
    editing.value = null
    await refreshOverview()
    notice.value = form.id ? 'کتاب ویرایش شد.' : 'کتاب جدید اضافه شد.'
  } catch (cause) {
    actionError.value = errorMessage(cause, 'ذخیرهٔ کتاب انجام نشد.')
  } finally {
    savingBook.value = false
  }
}

function askDelete(bookId: string) {
  actionError.value = ''
  notice.value = ''
  pendingDeleteId.value = bookId
}

function cancelDelete() {
  pendingDeleteId.value = null
}

async function confirmDelete(bookId: string) {
  actionError.value = ''
  try {
    await deleteAdminBook(bookId)
    pendingDeleteId.value = null
    await refreshOverview()
    notice.value = 'کتاب حذف شد.'
  } catch (cause) {
    actionError.value = errorMessage(cause, 'حذف کتاب انجام نشد.')
  }
}

async function changeRole(user: AdminUser, event: Event) {
  const role = (event.target as HTMLSelectElement).value as AdminRole
  actionError.value = ''
  notice.value = ''
  try {
    const updated = await updateAdminUser(user.id, { role })
    users.value = users.value.map((item) => (item.id === updated.id ? updated : item))
    notice.value = `نقش ${updated.fullName} به «${roleLabel[updated.role]}» تغییر کرد.`
  } catch (cause) {
    actionError.value = errorMessage(cause, 'تغییر نقش کاربر انجام نشد.')
  }
}

async function toggleActive(user: AdminUser) {
  actionError.value = ''
  notice.value = ''
  try {
    const updated = await updateAdminUser(user.id, { isActive: !user.isActive })
    users.value = users.value.map((item) => (item.id === updated.id ? updated : item))
    notice.value = updated.isActive
      ? `${updated.fullName} فعال شد.`
      : `${updated.fullName} غیرفعال شد.`
  } catch (cause) {
    actionError.value = errorMessage(cause, 'تغییر وضعیت کاربر انجام نشد.')
  }
}

onMounted(load)
</script>

<template>
  <div class="app-shell">
    <AppHeader />

    <div class="console">
      <PanelShell
        panel-label="پنل مدیریت"
        title="کتابخانه دیجیتال"
        subtitle="کنسول مدیریت"
        nav-label="منوی مدیریت"
        :groups="navGroups"
        :active="active"
        :user="panelUser"
        @select="selectSection"
        @logout="signOut"
      />

      <main class="dash-main console-main">
        <h1>داشبورد مدیریت</h1>

        <p v-if="isLoading" class="dash-note">در حال بارگذاری اطلاعات مدیریت…</p>
        <p v-else-if="loadError" class="form-error" role="alert">{{ loadError }}</p>
        <p v-if="actionError" class="form-error" role="alert">{{ actionError }}</p>
        <p v-if="notice" class="notice" role="status" aria-live="polite">{{ notice }}</p>

        <template v-if="active === 'overview'">
          <h2>نمای کلی</h2>

          <div class="stats-grid">
            <div v-for="card in statCards" :key="card.label" class="stat-card">
              <span class="stat-value">{{ card.value }}</span>
              <span class="stat-label">{{ card.label }}</span>
            </div>
          </div>

          <section class="dash-block">
            <h3>آخرین سفارش‌ها</h3>
            <div v-if="stats?.recentOrders.length" class="admin-table-wrap">
              <table class="dash-table">
                <caption class="sr-only">
                  پنج سفارش آخر
                </caption>
                <thead>
                  <tr>
                    <th scope="col">سفارش</th>
                    <th scope="col">مشتری</th>
                    <th scope="col">تاریخ</th>
                    <th scope="col">مبلغ</th>
                    <th scope="col">وضعیت</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="order in stats.recentOrders" :key="order.code">
                    <td>{{ order.code }}</td>
                    <td class="admin-email">{{ order.customerEmail }}</td>
                    <td>{{ formatDate(order.createdAt) }}</td>
                    <td>{{ formatPrice(order.total) }}</td>
                    <td>
                      <span
                        class="badge"
                        :class="order.status === 'paid' ? 'badge-paid' : 'badge-pending'"
                      >
                        {{ statusLabel[order.status] ?? order.status }}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <p v-else class="dash-note">هنوز سفارشی ثبت نشده است.</p>
          </section>
        </template>

        <template v-else-if="active === 'books'">
          <h2>کتاب‌ها</h2>

          <div class="admin-toolbar">
            <form class="admin-search" aria-label="جست‌وجوی کتاب‌ها" @submit.prevent="searchBooks">
              <label class="sr-only" for="admin-book-query">عنوان، نویسنده یا ناشر</label>
              <input
                id="admin-book-query"
                v-model="bookQuery"
                class="input"
                type="search"
                placeholder="عنوان، نویسنده یا ناشر"
              />
              <button type="submit" class="btn-outline">جست‌وجو</button>
            </form>
            <button type="button" class="btn-primary" @click="startCreate">کتاب جدید</button>
          </div>

          <form v-if="editing" class="admin-form" aria-label="فرم کتاب" @submit.prevent="saveBook">
            <h3>{{ editing.id ? `ویرایش «${editing.title}»` : 'کتاب جدید' }}</h3>

            <div class="admin-form-grid">
              <label>
                عنوان
                <input v-model="editing.title" class="input" type="text" required />
              </label>
              <label>
                نویسنده
                <input v-model="editing.author" class="input" type="text" required />
              </label>
              <label>
                مترجم
                <input v-model="editing.translator" class="input" type="text" />
              </label>
              <label>
                ناشر
                <input v-model="editing.publisher" class="input" type="text" required />
              </label>
              <label>
                دسته
                <select v-model="editing.category" class="input">
                  <option v-for="category in categories" :key="category" :value="category">
                    {{ category }}
                  </option>
                </select>
              </label>
              <label>
                قیمت (تومان)
                <input v-model.number="editing.price" class="input" type="number" min="0" step="1000" />
              </label>
              <label>
                تخفیف (٪)
                <input
                  v-model="editing.discountPercent"
                  class="input"
                  type="number"
                  min="0"
                  max="90"
                />
              </label>
            </div>

            <label>
              معرفی
              <textarea v-model="editing.description" class="input textarea"></textarea>
            </label>
            <label>
              فهرست مطالب (هر خط یک فصل)
              <textarea v-model="editing.toc" class="input textarea"></textarea>
            </label>

            <div class="checkbox-row">
              <label><input v-model="editing.isNew" type="checkbox" /> تازه</label>
              <label><input v-model="editing.isBestseller" type="checkbox" /> پرفروش</label>
              <label><input v-model="editing.isSpecialOffer" type="checkbox" /> پیشنهاد ویژه</label>
            </div>

            <div class="admin-actions">
              <button type="submit" class="btn-primary" :disabled="savingBook">
                {{ savingBook ? 'در حال ذخیره…' : 'ذخیره کتاب' }}
              </button>
              <button type="button" class="btn-outline" @click="cancelEdit">انصراف</button>
            </div>
          </form>

          <div class="admin-table-wrap">
            <table class="dash-table">
              <caption class="sr-only">
                فهرست کتاب‌های سایت
              </caption>
              <thead>
                <tr>
                  <th scope="col">عنوان</th>
                  <th scope="col">نویسنده</th>
                  <th scope="col">دسته</th>
                  <th scope="col">قیمت</th>
                  <th scope="col">تخفیف</th>
                  <th scope="col">برچسب‌ها</th>
                  <th scope="col">عملیات</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="book in books" :key="book.id">
                  <td>{{ book.title }}</td>
                  <td>{{ book.author }}</td>
                  <td>{{ book.category }}</td>
                  <td>{{ formatPrice(book.price) }}</td>
                  <td>{{ book.discountPercent ? `${formatNumber(book.discountPercent)}٪` : '—' }}</td>
                  <td>
                    <span v-if="book.isNew" class="badge badge-paid">تازه</span>
                    <span v-if="book.isBestseller" class="badge badge-pending">پرفروش</span>
                    <span v-if="book.isSpecialOffer" class="badge badge-paid">ویژه</span>
                    <span
                      v-if="!book.isNew && !book.isBestseller && !book.isSpecialOffer"
                      class="dash-note"
                    >
                      —
                    </span>
                  </td>
                  <td>
                    <div v-if="pendingDeleteId === book.id" class="confirm-row">
                      <button
                        type="button"
                        class="btn-outline danger"
                        @click="confirmDelete(book.id)"
                      >
                        تأیید حذف
                      </button>
                      <button type="button" class="btn-outline" @click="cancelDelete">
                        انصراف
                      </button>
                    </div>
                    <div v-else class="admin-actions">
                      <button type="button" class="btn-outline" @click="startEdit(book)">
                        ویرایش
                      </button>
                      <button type="button" class="btn-outline danger" @click="askDelete(book.id)">
                        حذف
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <p v-if="!isLoading && !books.length" class="empty-state">کتابی با این عنوان پیدا نشد.</p>
        </template>

        <template v-else-if="active === 'users'">
          <h2>کاربران</h2>

          <div class="admin-table-wrap">
            <table class="dash-table">
              <caption class="sr-only">
                حساب‌های کاربری سایت
              </caption>
              <thead>
                <tr>
                  <th scope="col">نام</th>
                  <th scope="col">ایمیل</th>
                  <th scope="col">نقش</th>
                  <th scope="col">کتابخانه</th>
                  <th scope="col">سفارش‌ها</th>
                  <th scope="col">نقش‌های RBAC</th>
                  <th scope="col">وضعیت</th>
                  <th scope="col">عملیات</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="user in users" :key="user.id">
                  <td>{{ user.fullName }}</td>
                  <td class="admin-email">{{ user.email }}</td>
                  <td>
                    <label class="sr-only" :for="`role-${user.id}`">نقش {{ user.fullName }}</label>
                    <select
                      :id="`role-${user.id}`"
                      class="role-select"
                      :value="user.role"
                      @change="changeRole(user, $event)"
                    >
                      <option v-for="role in roleOptions" :key="role" :value="role">
                        {{ roleLabel[role] }}
                      </option>
                    </select>
                  </td>
                  <td>{{ formatNumber(user.libraryCount) }}</td>
                  <td>{{ formatNumber(user.orderCount) }}</td>
                  <td>
                    <span v-for="key in user.roles" :key="key" class="badge badge-paid">
                      {{ roleName(key) }}
                    </span>
                    <span v-if="!user.roles.length">—</span>
                  </td>
                  <td>
                    <span
                      class="badge"
                      :class="user.isActive ? 'badge-paid' : 'badge-blocked'"
                    >
                      {{ user.isActive ? 'فعال' : 'غیرفعال' }}
                    </span>
                  </td>
                  <td>
                    <button type="button" class="btn-outline" @click="toggleActive(user)">
                      {{ user.isActive ? 'غیرفعال کردن' : 'فعال‌سازی' }}
                    </button>
                    <button
                      v-if="auth.can('users.roles.manage')"
                      type="button"
                      class="btn-outline"
                      @click="startAssign(user)"
                    >
                      نقش‌ها
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <p v-if="!isLoading && !users.length" class="empty-state">کاربری ثبت نشده است.</p>

          <form
            v-if="assigning"
            class="admin-form"
            aria-label="فرم نقش‌های کاربر"
            @submit.prevent="saveUserRoles"
          >
            <h3>نقش‌های «{{ assigning.name }}»</h3>
            <p class="dash-note">
              یک کاربر می‌تواند چند نقش داشته باشد؛ دسترسی‌های او از مجموع این نقش‌ها محاسبه
              می‌شود.
            </p>
            <div class="permission-grid">
              <label v-for="role in roles" :key="role.key">
                <input v-model="assigning.keys" type="checkbox" :value="role.key" />
                {{ role.name }}
                <span class="dash-note">{{ role.key }}</span>
              </label>
            </div>
            <div class="admin-actions">
              <button type="submit" class="btn-primary">ذخیرهٔ نقش‌ها</button>
              <button type="button" class="btn-outline" @click="assigning = null">
                انصراف
              </button>
            </div>
          </form>
        </template>

        <template v-else-if="active === 'roles'">
          <h2>نقش‌ها و مجوزها</h2>
          <p class="dash-note">
            هر نقش مجموعه‌ای از مجوزهاست و هر کاربر می‌تواند چند نقش داشته باشد. تغییر نقش یک
            کاربر بلافاصله در پاسخ‌های سرور اعمال می‌شود.
          </p>

          <p v-if="rolesLoading" class="dash-note">در حال بارگذاری نقش‌ها…</p>

          <form
            v-if="auth.can('roles.manage')"
            class="admin-form"
            aria-label="فرم نقش جدید"
            @submit.prevent="saveRole"
          >
            <h3>نقش جدید</h3>
            <div class="admin-form-grid">
              <label>
                شناسه (انگلیسی)
                <input
                  v-model="roleForm.key"
                  class="input"
                  type="text"
                  required
                  placeholder="librarian"
                />
              </label>
              <label>
                نام نمایشی
                <input v-model="roleForm.name" class="input" type="text" required />
              </label>
            </div>
            <div class="admin-actions">
              <button type="submit" class="btn-primary">ساخت نقش</button>
            </div>
          </form>

          <div v-if="roles.length" class="admin-table-wrap">
            <table class="dash-table">
              <caption class="sr-only">
                نقش‌های تعریف‌شده و مجوزهای آن‌ها
              </caption>
              <thead>
                <tr>
                  <th scope="col">نقش</th>
                  <th scope="col">شناسه</th>
                  <th scope="col">مجوزها</th>
                  <th scope="col">کاربران</th>
                  <th scope="col">وضعیت</th>
                  <th scope="col">عملیات</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="role in roles" :key="role.id">
                  <td>{{ role.name }}</td>
                  <td class="admin-email">{{ role.key }}</td>
                  <td>{{ formatNumber(role.permissions.length) }}</td>
                  <td>{{ formatNumber(role.userCount) }}</td>
                  <td>
                    <span class="badge" :class="role.isActive ? 'badge-paid' : 'badge-blocked'">
                      {{ role.isActive ? 'فعال' : 'غیرفعال' }}
                    </span>
                  </td>
                  <td>
                    <div class="admin-actions">
                      <button
                        v-if="auth.can('roles.manage') && role.key !== 'super_admin'"
                        type="button"
                        class="btn-outline"
                        @click="startEditRole(role)"
                      >
                        ویرایش مجوزها
                      </button>
                      <button
                        v-if="auth.can('roles.manage') && !role.isSystem"
                        type="button"
                        class="btn-outline danger"
                        @click="removeRole(role)"
                      >
                        حذف
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <form
            v-if="editingRole"
            class="admin-form"
            aria-label="فرم مجوزهای نقش"
            @submit.prevent="saveRolePermissions"
          >
            <h3>مجوزهای «{{ editingRole.name }}»</h3>
            <fieldset v-for="group in permissionGroups" :key="group.name" class="permission-group">
              <legend>{{ group.name }}</legend>
              <label v-for="permission in group.items" :key="permission.key">
                <input
                  v-model="editingRole.permissions"
                  type="checkbox"
                  :value="permission.key"
                />
                {{ permission.label }}
              </label>
            </fieldset>
            <div class="admin-actions">
              <button type="submit" class="btn-primary">ذخیرهٔ مجوزها</button>
              <button type="button" class="btn-outline" @click="editingRole = null">
                انصراف
              </button>
            </div>
          </form>

          <p v-if="!rolesLoading && !roles.length" class="empty-state">نقشی تعریف نشده است.</p>
        </template>

        <template v-else-if="active === 'audit'">
          <h2>تاریخچهٔ فعالیت</h2>
          <p class="dash-note">
            تغییرات حساس مانند نقش کاربران، مجوزهای نقش‌ها و تغییر کاتالوگ با کاربر و زمان ثبت
            می‌شوند.
          </p>

          <p v-if="auditLoading" class="dash-note">در حال بارگذاری تاریخچه…</p>

          <div v-if="auditEntries.length" class="admin-table-wrap">
            <table class="dash-table">
              <caption class="sr-only">
                آخرین رویدادهای مدیریتی
              </caption>
              <thead>
                <tr>
                  <th scope="col">زمان</th>
                  <th scope="col">کاربر</th>
                  <th scope="col">اقدام</th>
                  <th scope="col">موضوع</th>
                  <th scope="col">جزئیات</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="entry in auditEntries" :key="entry.id">
                  <td>{{ formatDate(entry.createdAt) }}</td>
                  <td class="admin-email">{{ entry.actorEmail }}</td>
                  <td>{{ actionLabel[entry.action] ?? entry.action }}</td>
                  <td>{{ entry.entityType }} / {{ entry.entityId }}</td>
                  <td>{{ entry.detail }}</td>
                </tr>
              </tbody>
            </table>
          </div>

          <p v-if="!auditLoading && !auditEntries.length" class="empty-state">
            هنوز رویدادی ثبت نشده است.
          </p>
        </template>
      </main>
    </div>

    <AppFooter />
  </div>
</template>
