/**
 * First-Aid Catalog Retriever
 * 
 * CONSTRAIN: Retrieves relevant context from catalog to ground LLM responses
 * 
 * Addresses Python tooling mismatch by:
 * - Implementing retrieval in Node.js (no Python dependencies)
 * - Providing same grounding capability as Python tools
 */

export class FirstAidRetriever {
  constructor(catalog) {
    this.catalog = catalog;
  }

  /**
   * Search catalog for relevant first-aid information
   * 
   * CONSTRAIN: Provides model with verified catalog data to reduce hallucination
   * 
   * @param {string} situation - Emergency situation
   * @param {string} ageGroup - Age group (Adult/Child)
   * @returns {string[]} List of relevant context strings
   */
  search(situation, ageGroup) {
    const situationLower = situation.toLowerCase();
    const relevantItems = [];
    
    // Find matching emergency types
    for (const [emergencyType, data] of Object.entries(this.catalog)) {
      const keywords = data.keywords || [];
      if (keywords.some(keyword => situationLower.includes(keyword))) {
        const ageData = data[ageGroup.toLowerCase()] || {};
        
        // Extract structured information
        const contextParts = [];
        
        if (ageData.immediate_actions) {
          contextParts.push(
            `Immediate Actions: ${ageData.immediate_actions.join(', ')}`
          );
        }
        
        if (ageData.steps) {
          contextParts.push(
            `Steps: ${ageData.steps.join('; ')}`
          );
        }
        
        if (ageData.seek_help) {
          contextParts.push(
            `When to Seek Help: ${ageData.seek_help.join(', ')}`
          );
        }
        
        if (ageData.warnings) {
          contextParts.push(
            `Warnings: ${ageData.warnings.join(', ')}`
          );
        }
        
        if (contextParts.length > 0) {
          relevantItems.push(
            `${emergencyType.toUpperCase()}: ${contextParts.join(' | ')}`
          );
        }
      }
    }
    
    return relevantItems.slice(0, 3); // Return top 3 matches
  }
}

