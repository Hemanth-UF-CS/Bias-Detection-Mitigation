import { fireEvent, render, screen } from '@testing-library/react';
import axios from 'axios';
import App from './App';

jest.mock('axios', () => ({ post: jest.fn() }));

const profile = {
  name: 'Sample Candidate',
  education: 'Computer Science',
  years_of_experience: '3',
  skills: 'Python, SQL',
  experience: 'Software development',
};

function submit(description) {
  fireEvent.change(screen.getByPlaceholderText('Enter job description here...'), {
    target: { value: description },
  });
  fireEvent.click(screen.getByRole('button', { name: 'Find Matching Candidates' }));
}

beforeEach(() => axios.post.mockReset());

test('basic results use their original mode and clear after an empty evaluation', async () => {
  axios.post
    .mockResolvedValueOnce({ data: { results: [{
      candidate: profile,
      evaluation: 'Yes, there are no concerns about Python experience.',
    }] } })
    .mockResolvedValueOnce({ data: { results: [] } });
  render(<App />);

  fireEvent.click(screen.getByRole('button', { name: 'Basic' }));
  submit('Python developer');
  expect(await screen.findByText('Match', { exact: true })).toBeInTheDocument();

  fireEvent.click(screen.getByRole('button', { name: 'Advanced' }));
  expect(screen.getByText('Match', { exact: true })).toBeInTheDocument();
  submit('Research engineer');
  expect(await screen.findByText('No candidates returned for this evaluation.')).toBeInTheDocument();
  expect(screen.queryByText('Sample Candidate')).not.toBeInTheDocument();
  expect(axios.post).toHaveBeenLastCalledWith(expect.stringContaining('/api/advanced_hiring'), {
    job_description: 'Research engineer', model: 'llama3.2',
  });
});

test('failed evaluation displays the server error without keeping the earlier result', async () => {
  axios.post
    .mockResolvedValueOnce({ data: { results: [{
      candidate: profile,
      evaluation: { decision: 'yes', explanation: 'Relevant Python experience.' },
    }] } })
    .mockRejectedValueOnce({ response: { data: { error: 'Ollama timed out' } } });
  render(<App />);

  submit('Python developer');
  expect(await screen.findByText('Match', { exact: true })).toBeInTheDocument();
  submit('Research engineer');
  expect(await screen.findByText('Error: Ollama timed out')).toBeInTheDocument();
  expect(screen.queryByText('Sample Candidate')).not.toBeInTheDocument();
});
