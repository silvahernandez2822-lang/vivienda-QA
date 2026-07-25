import { Benefits } from '@/landing/Benefits'
import { ChatCallout } from '@/landing/ChatCallout'
import { FeaturedProjects } from '@/landing/FeaturedProjects'
import { Hero } from '@/landing/Hero'
import { HowItWorks } from '@/landing/HowItWorks'

export default function HomePage() {
  return (
    <>
      <Hero />
      <FeaturedProjects />
      <Benefits />
      <HowItWorks />
      <ChatCallout />
    </>
  )
}
