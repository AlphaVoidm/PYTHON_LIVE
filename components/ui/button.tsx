import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";
import type { ButtonHTMLAttributes } from "react";

const buttonVariants = cva(
  "pixel-press inline-flex items-center justify-center gap-2 border-2 font-display font-semibold select-none disabled:opacity-50 disabled:pointer-events-none min-h-11 px-4 py-2 text-[15px] leading-none cursor-pointer",
  {
    variants: {
      variant: {
        primary:
          "bg-accent-deep text-white border-line hover:bg-accent hover:text-[#17102b]",
        run: "bg-good text-[#06230f] border-line hover:brightness-110",
        yellow:
          "bg-pyyellow text-[#1a1400] border-line hover:brightness-105",
        surface: "bg-surface text-text border-line hover:bg-surface2",
        ghost: "bg-transparent text-text border-transparent hover:bg-surface2 shadow-none",
        danger: "bg-bad text-[#2b0000] border-line hover:brightness-110",
      },
      size: {
        sm: "min-h-9 px-3 text-sm",
        md: "min-h-11 px-4",
        lg: "min-h-12 px-6 text-base",
      },
    },
    defaultVariants: { variant: "surface", size: "md" },
  },
);

export interface ButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {}

export function Button({ className, variant, size, ...props }: ButtonProps) {
  return (
    <button
      className={cn(buttonVariants({ variant, size }), className)}
      {...props}
    />
  );
}

export { buttonVariants };
