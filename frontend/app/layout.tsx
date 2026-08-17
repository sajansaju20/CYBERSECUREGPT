import type { Metadata, Viewport } from 'next';
import { Inter, JetBrains_Mono } from 'next/font/google';
import './globals.css';

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-sans',
  display: 'swap',
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ['latin'],
  variable: '--font-mono',
  display: 'swap',
});

export const metadata: Metadata = {
  title: 'CyberSecureGPT — Learn. Investigate. Defend.',
  description:
    'AI-native cybersecurity assistant combining conversational intelligence, threat investigation, vulnerability remediation, CTF coaching, and APK static security analysis.',
  keywords: [
    'Cybersecurity AI',
    'Threat Intelligence',
    'SOC Auto Patch',
    'Blind Spot Analyzer',
    'APK Malware Analysis',
    'CTF Assistant',
    'CyberSecureGPT',
  ],
  authors: [{ name: 'CyberSecureGPT Security Core' }],
  icons: {
    icon: [
      { url: '/icon.png', type: 'image/png' },
      { url: '/favicon.ico', sizes: 'any' },
    ],
    shortcut: '/favicon.ico',
    apple: '/apple-touch-icon.png',
  },
};

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  maximumScale: 1,
  themeColor: '#050505',
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`dark ${inter.variable} ${jetbrainsMono.variable}`} style={{ colorScheme: 'dark' }}>
      <head>
        <link rel="icon" href="/icon.png" type="image/png" />
        <link rel="shortcut icon" href="/favicon.ico" />
        <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
      </head>
      <body className="min-h-screen bg-[#050505] text-[#F5F5F5] font-sans antialiased selection:bg-purple-900/50 selection:text-white">
        {children}
      </body>
    </html>
  );
}
