/** @type {import('next').NextConfig} */
const backendUrl = process.env.BACKEND_URL?.replace(/\/+$/, '');
if (!backendUrl || !/^https?:\/\//.test(backendUrl)) {
  throw new Error('请在 .env.local 中配置有效的 BACKEND_URL，参考 .env.example/frontend.env.example');
}
const config = { async rewrites() { return [{ source: '/api/:path*', destination: `${backendUrl}/api/:path*` }]; } };
module.exports = config;
