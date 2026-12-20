import { expect, test } from '@playwright/test'

import { ACCOUNTS, login } from './helpers'

test.describe('member panel', () => {
  test('shows the sections of the member role and tops up the wallet', async ({ page }) => {
    await login(page, ACCOUNTS.member.email, ACCOUNTS.member.password)
    await expect(page).toHaveURL(/\/dashboard$/)

    const nav = page.getByRole('navigation', { name: 'منوی داشبورد' })
    for (const label of [
      'خلاصه',
      'کتابخانه من',
      'علاقه‌مندی‌ها',
      'کیف پول',
      'سفارش‌ها',
      'حساب کاربری',
    ]) {
      await expect(nav.getByRole('button', { name: label, exact: true })).toBeVisible()
    }

    // Library section loads from the API (seeded account owns books).
    await nav.getByRole('button', { name: 'کتابخانه من', exact: true }).click()
    await expect(page.getByRole('heading', { name: 'کتابخانه من', exact: true })).toBeVisible()
    await expect(page.getByText('هنوز کتابی نخریده‌اید.')).toHaveCount(0)

    // Wallet top-up writes to the database and returns a status message.
    await nav.getByRole('button', { name: 'کیف پول', exact: true }).click()
    await expect(page.getByRole('heading', { name: 'کیف پول', exact: true })).toBeVisible()
    await page.locator('#topup-amount').fill('50000')
    await page.getByRole('button', { name: 'شارژ کیف پول' }).click()
    await expect(page.getByText('کیف پول شارژ شد.')).toBeVisible()
    await expect(page.getByText('شارژ کیف پول').first()).toBeVisible()

    // Orders and profile sections render without errors.
    await nav.getByRole('button', { name: 'سفارش‌ها', exact: true }).click()
    await expect(page.getByRole('heading', { name: 'سفارش‌ها', exact: true })).toBeVisible()
    await nav.getByRole('button', { name: 'حساب کاربری', exact: true }).click()
    await expect(page.getByText(ACCOUNTS.member.email)).toBeVisible()
  })
})
