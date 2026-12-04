'use client'

import { useEffect, useRef, useState, type KeyboardEvent } from 'react'

export function SiteMobileNavigation() {
  const [isOpen, setIsOpen] = useState(false)
  const triggerRef = useRef<HTMLButtonElement>(null)
  const panelRef = useRef<HTMLElement>(null)

  useEffect(() => {
    const desktopViewport = window.matchMedia('(min-width: 48rem)')
    const closeOnDesktop = (event: MediaQueryListEvent) => {
      if (event.matches) setIsOpen(false)
    }

    desktopViewport.addEventListener('change', closeOnDesktop)
    return () => desktopViewport.removeEventListener('change', closeOnDesktop)
  }, [])

  useEffect(() => {
    if (!isOpen) return

    const closeOnOutsidePointer = (event: PointerEvent) => {
      const target = event.target
      if (!(target instanceof Node)) return
      if (triggerRef.current?.contains(target) || panelRef.current?.contains(target)) return

      setIsOpen(false)
    }

    document.addEventListener('pointerdown', closeOnOutsidePointer)
    return () => document.removeEventListener('pointerdown', closeOnOutsidePointer)
  }, [isOpen])

  const closeOnEscape = (event: KeyboardEvent<HTMLElement>) => {
    if (event.key !== 'Escape' || !isOpen) return

    event.preventDefault()
    setIsOpen(false)
    triggerRef.current?.focus()
  }

  return (
    <>
      <button
        aria-controls="mobile-navigation"
        aria-expanded={isOpen}
        aria-label={isOpen ? 'Fechar navegação' : 'Abrir navegação'}
        className="site-mobile-navigation__trigger col-start-2 row-start-1 inline-flex h-11 w-11 items-center justify-center justify-self-end rounded-lg border-0 bg-transparent p-0 text-cream md:hidden"
        onClick={() => setIsOpen((open) => !open)}
        onKeyDown={closeOnEscape}
        ref={triggerRef}
        type="button"
      >
        <span aria-hidden="true" className="site-menu-icon" />
      </button>
      <nav
        aria-label="Navegação institucional"
        className="site-mobile-navigation__panel col-span-full mt-2 border-t border-cream/20 pt-2 md:hidden"
        hidden={!isOpen}
        id="mobile-navigation"
        onKeyDown={closeOnEscape}
        ref={panelRef}
      >
        <ul className="m-0 grid list-none grid-cols-2 gap-x-5 p-0 text-sm font-semibold">
          <li>
            <a
              className="inline-flex min-h-11 w-full items-center text-cream underline-offset-8 hover:underline"
              href="#inicio"
              onClick={() => setIsOpen(false)}
            >
              Início
            </a>
          </li>
          <li>
            <a
              className="inline-flex min-h-11 w-full items-center text-cream underline-offset-8 hover:underline"
              href="#destaques"
              onClick={() => setIsOpen(false)}
            >
              Destaques
            </a>
          </li>
          <li>
            <a
              className="inline-flex min-h-11 w-full items-center text-cream underline-offset-8 hover:underline"
              href="#sobre-goodz"
              onClick={() => setIsOpen(false)}
            >
              Sobre a GOODZ
            </a>
          </li>
          <li>
            <a
              className="inline-flex min-h-11 w-full items-center text-cream underline-offset-8 hover:underline"
              href="#como-pedir"
              onClick={() => setIsOpen(false)}
            >
              Como pedir
            </a>
          </li>
        </ul>
      </nav>
    </>
  )
}
