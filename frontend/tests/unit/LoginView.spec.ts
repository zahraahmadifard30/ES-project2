import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'
import { createPinia } from 'pinia'

import { ApiError } from '@/api/client'
import LoginView from '@/views/LoginView.vue'

const { pushSpy, loginMock, routeState } = vi.hoisted(() => ({
  pushSpy: vi.fn(async (_path: string) => {}),
  loginMock: vi.fn(),
  routeState: { query: {} as Record<string, string> },
}))

vi.mock('vue-router', async (importOriginal) => {
  const actual = await importOriginal<typeof import('vue-router')>()
  return {
    ...actual,
    useRouter: () => ({ push: pushSpy, replace: vi.fn(), back: vi.fn() }),
    useRoute: () => routeState,
  }
})

vi.mock('@/api/auth', () => ({
  login: loginMock,
  register: vi.fn(),
  fetchCurrentUser: vi.fn(),
}))

const RouterLinkStub = {
  props: { to: { type: [String, Object], required: true } },
  template: `<a :href="typeof to === 'string' ? to : to.path"><slot /></a>`,
}

function renderLogin() {
  return render(LoginView, {
    global: {
      plugins: [createPinia()],
      stubs: { RouterLink: RouterLinkStub },
    },
  })
}

function submitForm() {
  return fireEvent.submit(screen.getByRole('form', { name: 'فرم ورود' }))
}

describe('LoginView', () => {
  beforeEach(() => {
    pushSpy.mockClear()
    routeState.query = {}
    loginMock.mockReset()
    loginMock.mockResolvedValue({
      accessToken: 'token',
      tokenType: 'bearer',
      user: { id: 1, email: 'user@example.com', fullName: 'کاربر', role: 'user', createdAt: '' },
    })
  })

  it('renders the brand and the Persian subtitle', () => {
    renderLogin()

    expect(screen.getByRole('link', { name: 'کتابخانه دیجیتال' })).toBeTruthy()
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('ورود به حساب')
    expect(screen.getByText('برای دسترسی به کتابخانه وارد شوید')).toBeTruthy()
  })

  it('shows both required errors on an empty submit and does not navigate', async () => {
    renderLogin()

    await submitForm()

    expect(screen.getByText('ایمیل را وارد کنید.')).toBeTruthy()
    expect(screen.getByText('رمز عبور را وارد کنید.')).toBeTruthy()
    expect(pushSpy).not.toHaveBeenCalled()
    expect(loginMock).not.toHaveBeenCalled()
  })

  it('rejects a malformed email with the Persian message', async () => {
    const user = userEvent.setup()
    renderLogin()

    await user.type(screen.getByLabelText('ایمیل'), 'not-an-email')
    await user.type(screen.getByLabelText('رمز عبور'), 'secret')
    await submitForm()

    expect(screen.getByText('ایمیل معتبر نیست.')).toBeTruthy()
    expect(pushSpy).not.toHaveBeenCalled()
  })

  it('shows the success notice and redirects to the dashboard on valid input', async () => {
    const user = userEvent.setup()
    renderLogin()

    await user.type(screen.getByLabelText('ایمیل'), 'user@example.com')
    await user.type(screen.getByLabelText('رمز عبور'), 'secret')
    await submitForm()

    expect(await screen.findByText('ورود موفقیت‌آمیز بود.')).toBeTruthy()
    expect(pushSpy).toHaveBeenCalledWith('/dashboard')
  })

  it('sends an administrator to the console by default', async () => {
    const user = userEvent.setup()
    loginMock.mockResolvedValue({
      accessToken: 'admin-token',
      tokenType: 'bearer',
      user: {
        id: 2,
        email: 'admin@example.com',
        fullName: 'مدیر کتابخانه',
        role: 'admin',
        createdAt: '',
      },
    })
    renderLogin()

    await user.type(screen.getByLabelText('ایمیل'), 'admin@example.com')
    await user.type(screen.getByLabelText('رمز عبور'), 'admin12345')
    await submitForm()

    expect(await screen.findByText('ورود موفقیت‌آمیز بود.')).toBeTruthy()
    expect(pushSpy).toHaveBeenCalledWith('/admin')
  })

  it('returns to the requested page after login', async () => {
    const user = userEvent.setup()
    routeState.query = { redirect: '/read/b1' }
    renderLogin()

    await user.type(screen.getByLabelText('ایمیل'), 'user@example.com')
    await user.type(screen.getByLabelText('رمز عبور'), 'secret')
    await submitForm()

    expect(await screen.findByText('ورود موفقیت‌آمیز بود.')).toBeTruthy()
    expect(pushSpy).toHaveBeenCalledWith('/read/b1')
  })

  it('shows the API error when the credentials are rejected', async () => {
    const user = userEvent.setup()
    loginMock.mockRejectedValue(new ApiError('ایمیل یا رمز عبور نادرست است.', 401))
    renderLogin()

    await user.type(screen.getByLabelText('ایمیل'), 'user@example.com')
    await user.type(screen.getByLabelText('رمز عبور'), 'wrong-pass')
    await submitForm()

    expect(await screen.findByRole('alert')).toHaveProperty(
      'textContent',
      'ایمیل یا رمز عبور نادرست است.',
    )
    expect(pushSpy).not.toHaveBeenCalled()
  })

  it('links to the register route', () => {
    renderLogin()

    const link = screen.getByRole('link', { name: 'ثبت‌نام کنید' })

    expect(link.getAttribute('href')).toBe('/register')
  })
})
