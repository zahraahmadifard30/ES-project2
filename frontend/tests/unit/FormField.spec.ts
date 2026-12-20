import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'

import FormField from '@/components/ui/FormField.vue'

describe('FormField', () => {
  it('renders a label associated with an LTR email input and reports no invalid state', () => {
    render(FormField, {
      props: {
        label: 'ایمیل',
        name: 'email',
        type: 'email',
        ltr: true,
        autocomplete: 'email',
        modelValue: '',
      },
    })

    const input = screen.getByLabelText('ایمیل') as HTMLInputElement

    expect(input.tagName).toBe('INPUT')
    expect(input.type).toBe('email')
    expect(input.dir).toBe('ltr')
    expect(input.getAttribute('autocomplete')).toBe('email')
    expect(input.getAttribute('aria-invalid')).toBe('false')
  })

  it('renders an alert error and links it to the invalid input', () => {
    render(FormField, {
      props: {
        label: 'ایمیل',
        name: 'email',
        type: 'email',
        error: 'ایمیل معتبر نیست.',
        modelValue: 'x',
      },
    })

    const input = screen.getByLabelText('ایمیل')
    const alert = screen.getByRole('alert')

    expect(alert.textContent).toBe('ایمیل معتبر نیست.')
    expect(input.getAttribute('aria-invalid')).toBe('true')
    expect(input.getAttribute('aria-describedby')).toBe(alert.id)
    expect(alert.id).not.toBe('')
  })

  it('toggles the password visibility and swaps the button label', async () => {
    const user = userEvent.setup()

    render(FormField, {
      props: {
        label: 'رمز عبور',
        name: 'password',
        type: 'password',
        autocomplete: 'current-password',
        modelValue: '',
      },
    })

    const input = screen.getByLabelText('رمز عبور') as HTMLInputElement
    expect(input.type).toBe('password')

    await user.click(screen.getByRole('button', { name: 'نمایش رمز' }))
    expect(input.type).toBe('text')

    await user.click(screen.getByRole('button', { name: 'مخفی کردن رمز' }))
    expect(input.type).toBe('password')
  })
})
