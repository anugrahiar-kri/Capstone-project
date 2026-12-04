export async function authenticatedFetch(input: RequestInfo | URL, init?: RequestInit): Promise<Response> {
  const response = await fetch(input, init)
  if (response.status === 401) window.dispatchEvent(new Event('netpulse-session-expired'))
  return response
}
