export async function GET() {
  return Response.json({ timeline: [], commands: [], tests: [], fixes: [], meetings: [], artifacts: [] })
}
