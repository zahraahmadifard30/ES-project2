import { expect, test } from '@playwright/test'

import { ACCOUNTS, login } from './helpers'

test.describe('content manager console (books)', () => {
  test('creates, searches, edits, publishes and deletes a book', async ({ page }) => {
    const title = `کتاب آزمایشی ${Date.now()}`

    await login(page, ACCOUNTS.staff.email, ACCOUNTS.staff.password)
    await expect(page).toHaveURL(/\/admin$/)

    const nav = page.getByRole('navigation', { name: 'منوی مدیریت' })
    await nav.getByRole('button', { name: 'کتاب‌ها', exact: true }).click()
    await expect(page.getByRole('heading', { name: 'کتاب‌ها', exact: true })).toBeVisible()

    // Create.
    await page.getByRole('button', { name: 'کتاب جدید' }).click()
    const form = page.getByRole('form', { name: 'فرم کتاب' })
    await form.getByLabel('عنوان', { exact: true }).fill(title)
    await form.getByLabel('نویسنده', { exact: true }).fill('نویسنده آزمایشی')
    await form.getByLabel('ناشر', { exact: true }).fill('ناشر آزمایشی')
    await form.getByLabel('قیمت (تومان)', { exact: true }).fill('25000')
    await form.getByRole('button', { name: 'ذخیره کتاب' }).click()
    await expect(page.getByText('کتاب جدید اضافه شد.')).toBeVisible()

    // Search inside the admin table.
    const searchForm = page.getByRole('form', { name: 'جست‌وجوی کتاب‌ها' })
    await searchForm.locator('input[type="search"]').fill(title)
    await searchForm.getByRole('button', { name: 'جست‌وجو' }).click()
    const row = page.locator('tbody tr', { hasText: title })
    await expect(row).toBeVisible()

    // Edit the price.
    await row.getByRole('button', { name: 'ویرایش' }).click()
    const editForm = page.getByRole('form', { name: 'فرم کتاب' })
    await editForm.getByLabel('قیمت (تومان)', { exact: true }).fill('30000')
    await editForm.getByRole('button', { name: 'ذخیره کتاب' }).click()
    await expect(page.getByText('کتاب ویرایش شد.')).toBeVisible()

    // Validation: an empty title is rejected by the browser/server.
    await page.getByRole('button', { name: 'کتاب جدید' }).click()
    const invalidForm = page.getByRole('form', { name: 'فرم کتاب' })
    await invalidForm.getByRole('button', { name: 'ذخیره کتاب' }).click()
    await expect(invalidForm).toBeVisible()
    await invalidForm.getByRole('button', { name: 'انصراف' }).click()

    // The new book is visible in the public catalog.
    await page.goto(`/search?q=${encodeURIComponent(title)}`)
    await expect(page.getByRole('heading', { name: title, exact: true })).toBeVisible()

    // Delete with the two-step confirmation.
    await page.goto('/admin')
    await page
      .getByRole('navigation', { name: 'منوی مدیریت' })
      .getByRole('button', { name: 'کتاب‌ها', exact: true })
      .click()
    const searchAgain = page.getByRole('form', { name: 'جست‌وجوی کتاب‌ها' })
    await searchAgain.locator('input[type="search"]').fill(title)
    await searchAgain.getByRole('button', { name: 'جست‌وجو' }).click()

    const deleteRow = page.locator('tbody tr', { hasText: title })
    await expect(deleteRow).toBeVisible()
    await deleteRow.getByRole('button', { name: 'حذف', exact: true }).click()
    await deleteRow.getByRole('button', { name: 'تأیید حذف' }).click()
    await expect(page.getByText('کتاب حذف شد.')).toBeVisible()
    await expect(page.locator('tbody tr', { hasText: title })).toHaveCount(0)
  })
})

test.describe('super admin console (users, roles, audit)', () => {
  test('assigns content manager to a member, records it in audit, then removes it', async ({
    page,
  }) => {
    await login(page, ACCOUNTS.admin.email, ACCOUNTS.admin.password)
    await expect(page).toHaveURL(/\/admin$/)

    const nav = page.getByRole('navigation', { name: 'منوی مدیریت' })
    await nav.getByRole('button', { name: 'کاربران', exact: true }).click()
    await expect(page.getByRole('heading', { name: 'کاربران', exact: true })).toBeVisible()

    const saraRow = () => page.locator('tbody tr', { hasText: ACCOUNTS.member.email })
    await expect(saraRow()).toBeVisible()

    // Grant content_manager.
    await saraRow().getByRole('button', { name: 'نقش‌ها', exact: true }).click()
    const roleForm = page.getByRole('form', { name: 'فرم نقش‌های کاربر' })
    await roleForm.getByRole('checkbox', { name: /مدیر محتوا/ }).check()
    await roleForm.getByRole('button', { name: 'ذخیرهٔ نقش‌ها' }).click()
    await expect(page.getByText('نقش‌های سارا محمدی ذخیره شد.')).toBeVisible()
    await expect(saraRow().getByText('مدیر محتوا')).toBeVisible()

    // The change appears in the audit trail.
    await nav.getByRole('button', { name: 'تاریخچهٔ فعالیت', exact: true }).click()
    const auditTable = page.getByRole('table')
    await expect(auditTable.getByText('تغییر نقش کاربر').first()).toBeVisible()

    // Take the role back.
    await nav.getByRole('button', { name: 'کاربران', exact: true }).click()
    await expect(saraRow()).toBeVisible()
    await saraRow().getByRole('button', { name: 'نقش‌ها', exact: true }).click()
    const removeForm = page.getByRole('form', { name: 'فرم نقش‌های کاربر' })
    await removeForm.getByRole('checkbox', { name: /مدیر محتوا/ }).uncheck()
    await removeForm.getByRole('button', { name: 'ذخیرهٔ نقش‌ها' }).click()
    await expect(page.getByText('نقش‌های سارا محمدی ذخیره شد.')).toBeVisible()
    await expect(saraRow().getByText('مدیر محتوا')).toHaveCount(0)
  })

  test('creates a custom role, edits its permissions and deletes it', async ({ page }) => {
    const key = `e2e_role_${Date.now()}`

    await login(page, ACCOUNTS.admin.email, ACCOUNTS.admin.password)
    await expect(page).toHaveURL(/\/admin$/)

    await page
      .getByRole('navigation', { name: 'منوی مدیریت' })
      .getByRole('button', { name: 'نقش‌ها و مجوزها', exact: true })
      .click()
    await expect(page.getByRole('heading', { name: 'نقش‌ها و مجوزها', exact: true })).toBeVisible()

    // Create.
    const createForm = page.getByRole('form', { name: 'فرم نقش جدید' })
    await createForm.getByLabel('شناسه (انگلیسی)').fill(key)
    await createForm.getByLabel('نام نمایشی').fill('نقش آزمایشی')
    await createForm.getByRole('button', { name: 'ساخت نقش' }).click()
    await expect(page.getByText('نقش «نقش آزمایشی» ساخته شد.')).toBeVisible()

    const row = page.locator('tbody tr', { hasText: key })
    await expect(row).toBeVisible()

    // Edit permissions.
    await row.getByRole('button', { name: 'ویرایش مجوزها' }).click()
    const permForm = page.getByRole('form', { name: 'فرم مجوزهای نقش' })
    await permForm.locator('input[type="checkbox"][value="books.read"]').check()
    await permForm.getByRole('button', { name: 'ذخیرهٔ مجوزها' }).click()
    await expect(page.getByText('مجوزهای «نقش آزمایشی» ذخیره شد.')).toBeVisible()

    // Delete with the browser confirm dialog.
    page.once('dialog', (dialog) => dialog.accept())
    await row.getByRole('button', { name: 'حذف', exact: true }).click()
    await expect(page.getByText('نقش «نقش آزمایشی» حذف شد.')).toBeVisible()
    await expect(page.locator('tbody tr', { hasText: key })).toHaveCount(0)
  })
})
