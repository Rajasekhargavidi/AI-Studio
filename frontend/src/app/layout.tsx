import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Avatar Studio",
  description: "Create natural talking-head videos with your own face and voice.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-[#080812] text-white antialiased">
        {children}
      </body>
    </html>
  );
}
