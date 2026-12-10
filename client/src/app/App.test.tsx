import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import App from './App';

describe('KisanLens Edge App', () => {
  it('renders the application name', () => {
    render(<App />);

    expect(
      screen.getByText('KisanLens Edge', { exact: true }),
    ).toBeInTheDocument();
  });

  it('renders the Odia welcome heading', () => {
    render(<App />);

    expect(
      screen.getByRole('heading', {
        name: 'ନମସ୍କାର, କୃଷକ ଭାଇ ଓ ଭଉଣୀ',
      }),
    ).toBeInTheDocument();
  });

  it('renders the Odia welcome description', () => {
    render(<App />);

    expect(
      screen.getByText(
        'ଆପଣଙ୍କ ଧାନ ଫସଲର ସ୍ୱାସ୍ଥ୍ୟ ଯାଞ୍ଚ କରିବା ପାଇଁ KisanLens କୁ ସ୍ୱାଗତ।',
      ),
    ).toBeInTheDocument();
  });

  it('displays the application ready status', () => {
    render(<App />);

    expect(screen.getByText('ଆପ୍ ପ୍ରସ୍ତୁତ')).toBeInTheDocument();
  });

  it('renders the initialization confirmation', () => {
    render(<App />);

    expect(
      screen.getByText('KisanLens Edge is successfully initialized.'),
    ).toBeInTheDocument();
  });


  it('switches from Odia to English when clicked', () => {
    render(<App />);

    fireEvent.click(
      screen.getByRole('button', { name: 'Switch language to English' }),
    );

    expect(
      screen.getByRole('heading', { name: 'Hello, farmers!' }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole('button', { name: 'Switch language to ଓଡ଼ିଆ' }),
    ).toBeInTheDocument();
  });

  it('switches from English back to Odia when clicked again', () => {
    render(<App />);

    fireEvent.click(
      screen.getByRole('button', { name: 'Switch language to English' }),
    );

    fireEvent.click(
      screen.getByRole('button', { name: 'Switch language to ଓଡ଼ିଆ' }),
    );

    expect(
      screen.getByRole('heading', {
        name: 'ନମସ୍କାର, କୃଷକ ଭାଇ ଓ ଭଉଣୀ',
      }),
    ).toBeInTheDocument();
  });

  it('uses a main landmark for the application content', () => {
    render(<App />);

    expect(screen.getByRole('main')).toBeInTheDocument();
  });
});
