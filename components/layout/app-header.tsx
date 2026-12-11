import Link from "next/link";
import { getCurrentUser } from "@/lib/auth";
import { ButtonLink } from "@/components/ui/form";
import { Logo } from "./logo";
import { NavLinks } from "./nav-links";
import { SearchButton, SearchDialog } from "./search-dialog";
import { ThemeToggle } from "./theme-toggle";
import { UserMenu } from "./user-menu";
import { MobileNav } from "./mobile-nav";

export async function AppHeader({ wide = false }: { wide?: boolean }) {
  const user = await getCurrentUser();
  return (
    <header className="sticky top-0 z-20 border-b border-line bg-canvas/90 backdrop-blur">
      <div className={`mx-auto flex h-14 items-center gap-2 px-4 sm:gap-3 sm:px-6 ${wide ? "" : "max-w-7xl"}`}>
        <MobileNav />
        <Logo href={user ? "/dashboard" : "/"} />
        <NavLinks className="ml-4 hidden md:flex" />
        <div className="ml-auto flex items-center gap-1.5 sm:gap-2">
          <SearchButton />
          <ThemeToggle />
          {user ? (
            <UserMenu user={{ name: user.name, email: user.email, role: user.role }} />
          ) : (
            <>
              <Link href="/login" className="hidden rounded-md px-2.5 py-1.5 text-sm whitespace-nowrap text-ink-2 hover:text-ink sm:inline-block">
                Log in
              </Link>
              <ButtonLink href="/signup" className="py-1.5 whitespace-nowrap">
                Sign up
              </ButtonLink>
            </>
          )}
        </div>
      </div>
      <SearchDialog />
    </header>
  );
}
