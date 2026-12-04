import Image from 'next/image'
import { bootstrapWordmarkUrl } from '../content/release'

export function SiteWordmark() {
  if (!bootstrapWordmarkUrl) return <span>GOODZ AÇAÍ</span>

  return (
    <Image
      alt="GOODZ AÇAÍ"
      className="site-wordmark block h-auto w-18 sm:w-24 lg:w-28"
      height={320}
      loading="eager"
      src={bootstrapWordmarkUrl}
      unoptimized
      width={480}
    />
  )
}
