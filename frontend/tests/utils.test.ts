import { describe, expect, it } from 'vitest'
import { safeRedirect } from '@/redirect'
import { addDays, daysUntil } from '@/format'
import { categoryOf, iconUrl, type DeviceIconName } from '@/types'

describe('safeRedirect (open redirect protection)', () => {
  it('allows internal paths', () => {
    expect(safeRedirect('/meine-ausleihen')).toBe('/meine-ausleihen')
  })

  it.each(['https://evil.example.com', '//evil.example.com', 'javascript:alert(1)', undefined])(
    'blocks %s',
    (target) => {
      expect(safeRedirect(target)).toBe('/')
    },
  )
})

describe('date helpers', () => {
  it('adds days across month and year boundaries', () => {
    expect(addDays('2026-12-30', 3)).toBe('2027-01-02')
  })

  it('calculates remaining and overdue days', () => {
    expect(daysUntil('2026-12-05', '2026-12-01')).toBe(4)
    expect(daysUntil('2026-11-29', '2026-12-01')).toBe(-2)
  })
})

it('maps icons to categories and falls back for unknown icons', () => {
  expect(categoryOf('chromebook')).toBe('laptop')
  expect(iconUrl('unbekannt' as DeviceIconName)).toBe('/img/devices/laptop.svg')
})
