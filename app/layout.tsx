import EntryGate from './entry-gate';
import type { Metadata } from 'next';
import Link from 'next/link';
import './globals.css';
export const metadata:Metadata={title:'马原知识地图',description:'用基本原理理解现实世界'};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="zh-CN"><body><EntryGate><header><Link className="brand" href="/">马原知识地图 <span>ATLAS / 01</span></Link><nav><a href="/#modules">知识模块</a><a href="/#about">关于</a></nav><small>马克思主义基本原理 · 学习与分享</small></header>{children}<footer>用基本原理理解现实世界。<span>学习、复习、分享</span></footer></EntryGate></body></html>}

