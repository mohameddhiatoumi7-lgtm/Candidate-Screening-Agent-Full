/** @type {import('next').NextConfig} */
const nextConfig = {
  typescript: {
    ignoreBuildErrors: true,
  },

  images: {
    unoptimized: true,
  },

  async rewrites() {
    return [
      {
        // Proxy API quiz global & skills vers app1
        source: "/api/external/app1/:path*",
        destination:
          "https://leota-unmasticated-undilatorily.ngrok-free.dev/app1/:path*",
      },
      {
        // Proxy API matching vers app2
        source: "/api/external/app2/:path*",
        destination:
          "https://leota-unmasticated-undilatorily.ngrok-free.dev/app2/:path*",
      },
    ];
  },
};

export default nextConfig;
leota-unmasticated-undilatorily.ngrok-free.dev
