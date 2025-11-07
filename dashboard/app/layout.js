import './globals.css'

export const metadata = {
  title: 'IntelliTraffic Dashboard',
  description: 'AI-Powered Traffic Analysis System',
}

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
