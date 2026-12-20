import { expect, test } from '@playwright/test'

import { ACCOUNTS, login } from './helpers'

test.describe('authentication and role based landing', () => {
  test('admin lands on the admin console and sees all five sections', async ({ page }) => {
    await login(page, ACCOUNTS.admin.email, ACCOUNTS.admin.password)
    await expect(page).toHaveURL(/\/admin$/)

    const nav = page.getByRole('navigation', { name: 'منوی مدیریت' })
    for (const label of ['نمای کلی', 'کتاب‌ها', 'کاربران', 'نقش‌ها و مجوزها', 'تاریخچهٔ فعالیت']) {
      await expect(nav.getByRole('button', { name: label, exact: true })).toBeVisible()
    }
  })

  test('staff with two roles sees only the sections of those roles', async ({ page }) => {
    await login(page, ACCOUNTS.staff.email, ACCOUNTS.staff.password)
    await expect(page).toHaveURL(/\/admin$/)

    const nav = page.getByRole('navigation', { name: 'منوی مدیریت' })
    for (const label of ['نمای کلی', 'کتاب‌ها', 'کاربران', 'تاریخچهٔ فعالیت']) {
      await expect(nav.getByRole('button', { name: label, exact: true })).toBeVisible()
    }
    // reza has content_manager + support_agent, never roles.read.
    await expect(nav.getByRole('button', { name: 'نقش‌ها و مجوزها', exact: true })).toHaveCount(0)
  })

  test('member lands on the user panel and is redirected away from /admin', async ({ page }) => {
    await login(page, ACCOUNTS.member.email, ACCOUNTS.member.password)
    await expect(page).toHaveURL(/\/dashboard$/)
    await expect(page.getByRole('heading', { name: 'داشبورد من' })).toBeVisible()

    // The header must not offer the admin console to a member.
    await expect(page.getByRole('link', { name: 'مدیریت' })).toHaveCount(0)

    // Typing the URL by hand is stopped by the router guard.
    await page.goto('/admin')
    await expect(page).toHaveURL(/\/dashboard$/)
    await expect(page).not.toHaveURL(/\/admin/)
  })

  test('wrong password shows the server message and stays on the login page', async ({ page }) => {
    await login(page, ACCOUNTS.member.email, 'wrong-password')
    await expect(page.getByRole('alert')).toContainText('ایمیل یا رمز عبور نادرست است.')
    await expect(page).toHaveURL(/\/login/)
  })

  test('sign out clears the session and returns to the landing page', async ({ page }) => {
    await login(page, ACCOUNTS.member.email, ACCOUNTS.member.password)
    await expect(page).toHaveURL(/\/dashboard$/)

    await page.getByRole('button', { name: 'خروج از حساب' }).click()
    await expect(page).toHaveURL(/\/$/)
    await expect(page.getByRole('link', { name: 'ورود' })).toBeVisible()

    await page.goto('/dashboard')
    await expect(page).toHaveURL(/\/login/)
  })

  test('a visitor can register and starts as a member', async ({ page }) => {
    const email = `e2e-${Date.now()}@example.com`

    await page.goto('/register')
    await page.getByLabel('نام و نام خانوادگی', { exact: true }).fill('کاربر آزمایشی')
    await page.getByLabel('ایمیل', { exact: true }).fill(email)
    await page.getByLabel('رمز عبور', { exact: true }).fill('password123')
    await page.getByLabel('تکرار رمز عبور', { exact: true }).fill('password123')
    await page.getByRole('button', { name: 'ساخت حساب' }).click()

    await expect(page).toHaveURL(/\/dashboard$/)
    await expect(page.getByRole('heading', { name: 'داشبورد من' })).toBeVisible()
    await expect(page.getByRole('link', { name: 'مدیریت' })).toHaveCount(0)
  })
})
