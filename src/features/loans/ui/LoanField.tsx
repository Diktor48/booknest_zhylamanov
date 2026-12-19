import type { AriaAttributes, ReactNode } from 'react';

interface LoanFieldProps {
  name: string;
  label: string;
  error?: string;
  checkbox?: boolean;
  children: (props: AriaAttributes & { id: string }) => ReactNode;
}

export function LoanField({ name, label, error, checkbox, children }: LoanFieldProps) {
  const id = `loan-${name}`;
  const control = children({ id, 'aria-invalid': error ? true : undefined, 'aria-describedby': error ? `${id}-error` : undefined });
  const caption = <label className={checkbox ? 'form__label form__label--inline' : 'form__label'} htmlFor={id}>{label}</label>;
  return <div className={checkbox ? 'form__field form__field--check' : 'form__field'}>
    {checkbox ? <>{control}{caption}</> : <>{caption}{control}</>}
    {error && <p className="form__error" id={`${id}-error`} role="alert">{error}</p>}
  </div>;
}
