/**
 * Persian validation messages, ported from the reference login screen.
 * Empty string means "valid".
 */
export function validateEmail(value: string): string {
  if (!value.trim()) return 'ایمیل را وارد کنید.'
  if (!/^\S+@\S+\.\S+$/.test(value.trim())) return 'ایمیل معتبر نیست.'
  return ''
}

export function validateRequired(value: string): string {
  return value ? '' : 'رمز عبور را وارد کنید.'
}

export function validateName(value: string): string {
  if (!value.trim()) return 'نام خود را وارد کنید.'
  if (value.trim().length < 3) return 'نام باید حداقل ۳ نویسه باشد.'
  return ''
}

export function validateSubject(value: string): string {
  return value.trim() ? '' : 'موضوع پیام را وارد کنید.'
}

export function validateMessage(value: string): string {
  if (!value.trim()) return 'متن پیام را وارد کنید.'
  if (value.trim().length < 10) return 'متن پیام باید حداقل ۱۰ نویسه باشد.'
  return ''
}
