import './globals.css';

export const metadata = {
  title: 'LuxeEstates — The Art of Exceptional Living',
  description: 'An invitation to the world\'s most extraordinary residences. AI-curated luxury living, tailored to your lifestyle.',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-luxury-midnight text-luxury-pearl antialiased overflow-x-hidden selection:bg-luxury-gold/20">
        {children}
      </body>
    </html>
  );
}
