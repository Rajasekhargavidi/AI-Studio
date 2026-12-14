/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // In production (Vercel), the frontend calls the Modal backend directly
  // via the URL stored in localStorage (BackendConfig component).
  // This proxy only applies in local development.
  async rewrites() {
    return process.env.NODE_ENV === "development"
      ? [
          { source: "/api/:path*",     destination: "http://localhost:8000/api/:path*" },
          { source: "/uploads/:path*", destination: "http://localhost:8000/uploads/:path*" },
          { source: "/outputs/:path*", destination: "http://localhost:8000/outputs/:path*" },
        ]
      : [];
  },
};

module.exports = nextConfig;
