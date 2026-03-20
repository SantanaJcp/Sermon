import { render, screen, waitFor } from '@testing-library/react'
import DashboardPage from '@/app/dashboard/page'

// Mock global fetch
global.fetch = jest.fn()

describe('DashboardPage', () => {
  it('renders sermon list', async () => {
    const mockSermons = [
      { id: '1', title: 'Sermon 1', upload_date: '2026-03-15', status: 'review', theme: 'Grace', summary: 'About grace', pastor_name: 'Pastor John' },
      { id: '2', title: 'Sermon 2', upload_date: '2026-03-08', status: 'approved', theme: 'Faith', summary: 'About faith', pastor_name: 'Pastor John' },
    ]
    ;(global.fetch as jest.Mock).mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(mockSermons),
    })

    render(<DashboardPage />)

    expect(await screen.findByText('Sermon 1')).toBeTruthy()
    expect(await screen.findByText('Sermon 2')).toBeTruthy()
  })
})
