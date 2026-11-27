import { describe, expect, it } from 'vitest'
import { safeRedirect } from '@/redirect'
import { addDays, daysUntil, formatDate, toIso } from '@/format'
import { categoryLabel, categoryOf, iconUrl, type DeviceIconName } from '@/types'

describe('safeRedirect (open redirect protection)', () => {
  it.each(['/', '/meine-ausleihen', '/geraete/3?x=1'])('allows internal path %s', (path) => {
    expect(safeRedirect(path)).toBe(path)
  })

  it.each([
    'https://evil.example.com',
    '//evil.example.com',
    '/\\evil.example.com',
    'javascript:alert(1)',
    undefined,
    ['/a', '/b'],
  ])('blocks %s', (target) => {
    expect(safeRedirect(target)).toBe('/')
  })
})

describe('date helpers', () => {
  it('formats local dates without timezone shift', () => {
    expect(toIso(new Date(2026, 11, 31, 23, 30))).toBe('2026-12-31')
  })

  it('adds days across month and year boundaries', () => {
    expect(addDays('2026-11-28', 7)).toBe('2026-12-05')
    expect(addDays('2026-12-30', 3)).toBe('2027-01-02')
  })

  it('shows dates in German format', () => {
    expect(formatDate('2026-12-01')).toBe('01.12.2026')
  })

  it('calculates remaining and overdue days', () => {
    expect(daysUntil('2026-12-05', '2026-12-01')).toBe(4)
    expect(daysUntil('2026-12-01', '2026-12-01')).toBe(0)
    expect(daysUntil('2026-11-29', '2026-12-01')).toBe(-2)
  })
})

describe('icons and categories', () => {
  it('maps every icon to a category', () => {
    expect(categoryOf('chromebook')).toBe('laptop')
    expect(categoryOf('presenter')).toBe('praesentation')
    expect(categoryLabel(categoryOf('arduino'))).toBe('Maker & Elektronik')
  })

  it('falls back to a default icon for unknown icons', () => {
    expect(iconUrl('beamer')).toBe('/img/devices/beamer.svg')
    expect(iconUrl('unbekannt' as DeviceIconName)).toBe('/img/devices/laptop.svg')
  })
})
