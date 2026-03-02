export async function GET() {
  return Response.json({ error: 'Summary will appear after build completes.' }, { status: 409 })
}
