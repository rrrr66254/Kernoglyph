export async function GET() {
  return Response.json({ messages: [] })
}

export async function POST() {
  return Response.json({ error: 'Chat unlocks when build is complete.' }, { status: 409 })
}
