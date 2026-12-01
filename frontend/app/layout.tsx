import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ProofLoop — Reality Verification for AI",
  description:
    "Observability records what the AI said. Reality Verification checks whether reality agrees.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
