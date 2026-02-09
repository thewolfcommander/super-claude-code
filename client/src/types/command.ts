export interface SlashCommand {
  name: string
  category: 'tools' | 'workflows'
  subcategory: string
  subcategoryLabel: string
  description: string
  hasArguments: boolean
  icon: string
  promptTemplate: string
}
