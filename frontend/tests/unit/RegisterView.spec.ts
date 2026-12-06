import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen, waitFor } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'
import { createPinia } from 'pinia'

import RegisterView from '@/views/RegisterView.vue'

const { pushSpy, registerMock } = vi.hoisted(() => ({
  pushSpy: vi.fn(async (_path: string) => {}),
  registerMock: vi.fn(),
}))

vi.mock('vue-router', async (importOriginal) => {
  const actual = await importOriginal<typeof import('vue-router')>()
  return {
    ...actual,
    useRouter: () => ({ push: pushSpy, replace: vi.fn() }),
  }
})

vi.mock('@/api/auth', () => ({
  login: vi.fn(),
  register: registerMock,
  fetchCurrentUser: vi.fn(),
}))

const RouterLinkStub = {
  props: { to: { type: [String, Object], required: true } },
  template: `<a :href="typeof to === 'string' ? to : to.path"><slot /></a>`,
}

function renderRegister() {
  return render(RegisterView, {
    global: { plugins: [createPinia()], stubs: { RouterLink: RouterLinkStub } },
  })
}

function submit() {
  return fireEvent.submit(screen.getByRole('form', { name: 'فرم ثبت‌نام' }))
}

describe('RegisterView', () => {
  beforeEach(() => {
    pushSpy.mockClear()
    registerMock.mockReset()
    registerMock.mockResolvedValue({
      accessToken: 'token',
      tokenType: 'bearer',
      user: { id: 2, email: 'new@example.com', fullName: 'کاربر تازه', role: 'user', createdAt: '' },
    })
  })

  it('renders the four fields and the heading', () => {
    renderRegister()

    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('ثبت‌نام')
    expect(screen.getByLabelText('نام و نام خانوادگی')).toBeTruthy()
    expect(screen.getByLabelText('ایمیل')).toBeTruthy()
    expect(screen.getByLabelText('رمز عبور')).toBeTruthy()
    expect(screen.getByLabelText('تکرار رمز عبور')).toBeTruthy()
  })

  it('requires a matching password of at least eight characters', async () => {
    const user = userEvent.setup()
    renderRegister()

    await user.type(screen.getByLabelText('نام و نام خانوادگی'), 'سارا محمدی')
    await user.type(screen.getByLabelText('ایمیل'), 'new@example.com')
    await user.type(screen.getByLabelText('رمز عبور'), 'short')
    await user.type(screen.getByLabelText('تکرار رمز عبور'), 'other')
    await submit()

    expect(screen.getByText('رمز عبور باید حداقل ۸ کاراکتر باشد.')).toBeTruthy()
    expect(screen.getByText('تکرار رمز عبور یکسان نیست.')).toBeTruthy()
    expect(registerMock).not.toHaveBeenCalled()
  })

  it('creates the account and opens the dashboard', async () => {
    const user = userEvent.setup()
    renderRegister()

    await user.type(screen.getByLabelText('نام و نام خانوادگی'), 'سارا محمدی')
    await user.type(screen.getByLabelText('ایمیل'), 'new@example.com')
    await user.type(screen.getByLabelText('رمز عبور'), 'secret123')
    await user.type(screen.getByLabelText('تکرار رمز عبور'), 'secret123')
    await submit()

    expect(registerMock).toHaveBeenCalledWith('سارا محمدی', 'new@example.com', 'secret123')
    await waitFor(() => expect(pushSpy).toHaveBeenCalledWith('/dashboard'))
  })
})
