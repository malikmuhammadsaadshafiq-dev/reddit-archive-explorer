import * as React from "react"
import { cn } from "@/lib/utils"

const buttonVariants = [
  {
    variant: "default",
    className: "bg-primary text-primary-foreground shadow hover:bg-primary/90"
  },
  {
    variant: "destructive",
    className: "bg-destructive text-destructive-foreground shadow-sm hover:bg-destructive/90"
  },
  {
    variant: "outline",
    className: "border border-input bg-background shadow-sm hover:bg-accent hover:text-accent-foreground"
  },
  {
    variant: "secondary",
    className: "bg-secondary text-secondary-foreground shadow-sm hover:bg-secondary/80"
  },
  {
    variant: "ghost",
    className: "hover:bg-accent hover:text-accent-foreground"
  },
  {
    variant: "link",
    className: "text-primary underline-offset-4 hover:underline"
  }
] as const

const sizeVariants = [
  { size: "default", className: "h-9 px-4 py-2" },
  { size: "sm", className: "h-8 rounded-md px-3 text-xs" },
  { size: "lg", className: "h-10 rounded-md px-8" },
  { size: "icon", className: "h-9 w-9" }
] as const

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "default" | "destructive" | "outline" | "secondary" | "ghost" | "link"
  size?: "default" | "sm" | "lg" | "icon"
  asChild?: boolean
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "default", size = "default", ...props }, ref) => {
    const variantClass = buttonVariants.find(v => v.variant === variant)?.className || ""
    const sizeClass = sizeVariants.find(s => s.size === size)?.className || ""

    return (
      <button
        className={cn(
          "inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium ring-offset-background transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 cursor-pointer transform active:scale-[0.98]",
          variantClass,
          sizeClass,
          className
        )}
        ref={ref}
        {...props}
      />
    )
  }
)

Button.displayName = "Button"

export { Button }