import { describe, expect, it } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'

import ContactView from '@/views/ContactView.vue'

const RouterLinkStub = {
  props: { to: { type: [String, Object], required: true } },
  template: `<a :href="typeof to === 'string' ? to : to.path"><slot /></a>`,
}

const SUCCESS = 'پیام شما ثبت شد. به‌زودی پاسخ می‌دهیم.'

function renderContact() {
  return render(ContactView, {
    global: { stubs: { RouterLink: RouterLinkStub, SearchBox: true } },
  })
}

function form() {
  return screen.getByRole('form', { name: 'فرم ارتباط با ما' })
}

function nameInput() {
  return screen.getByLabelText('نام و نام خانوادگی') as HTMLInputElement
}

describe('ContactView', () => {
  it('renders one h1, the four fields and the support channels', () => {
    renderContact()

    expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1)
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('ارتباط با ما')
    expect(nameInput()).toBeTruthy()
    expect(screen.getByLabelText('ایمیل')).toBeTruthy()
    expect(screen.getByLabelText('موضوع')).toBeTruthy()
    expect(screen.getByLabelText('متن پیام')).toBeTruthy()

    expect(screen.getByText('zahraahmadifard30@gmail.com')).toBeTruthy()
    expect(screen.getByText('۳۲۴۹۰۰۰۰')).toBeTruthy()
    expect(screen.getAllByText(/دانشگاه بزرگمهر قاینات/).length).toBeGreaterThan(0)
    expect(screen.getAllByText(/شنبه تا پنجشنبه/).length).toBeGreaterThan(0)
  })

  it('shows a Persian error for every empty field and no success notice', async () => {
    renderContact()

    await fireEvent.submit(form())

    expect(screen.getByText('نام خود را وارد کنید.')).toBeTruthy()
    expect(screen.getByText('ایمیل را وارد کنید.')).toBeTruthy()
    expect(screen.getByText('موضوع پیام را وارد کنید.')).toBeTruthy()
    expect(screen.getByText('متن پیام را وارد کنید.')).toBeTruthy()
    expect(screen.queryByText(SUCCESS)).toBeNull()
  })

  it('rejects a too-short message', async () => {
    const user = userEvent.setup()
    renderContact()

    await user.type(nameInput(), 'سارا محمدی')
    await user.type(screen.getByLabelText('ایمیل'), 'sara@example.com')
    await user.type(screen.getByLabelText('موضوع'), 'پیشنهاد')
    await user.type(screen.getByLabelText('متن پیام'), 'سلام')
    await fireEvent.submit(form())

    expect(screen.getByText('متن پیام باید حداقل ۱۰ نویسه باشد.')).toBeTruthy()
    expect(screen.queryByText(SUCCESS)).toBeNull()
  })

  it('confirms a valid message and clears the form', async () => {
    const user = userEvent.setup()
    renderContact()

    await user.type(nameInput(), 'سارا محمدی')
    await user.type(screen.getByLabelText('ایمیل'), 'sara@example.com')
    await user.type(screen.getByLabelText('موضوع'), 'پیگیری سفارش')
    await user.type(
      screen.getByLabelText('متن پیام'),
      'سلام، دربارهٔ سفارش ORD-1042 یک پرسش داشتم.',
    )
    await fireEvent.submit(form())

    expect(await screen.findByText(SUCCESS)).toBeTruthy()
    expect(nameInput().value).toBe('')
    expect(screen.getByLabelText('متن پیام')).toHaveProperty('value', '')
  })
})
