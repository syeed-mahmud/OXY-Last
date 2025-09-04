# Citation Enhancement Documentation

## Overview
The 4-model architecture has been enhanced with advanced citation management capabilities to handle legal, regulatory, incident, and technical information professionally. The system now provides proper attribution when available and graceful handling when citations aren't present.

## Enhanced Models

### Model T1 (Vector Database Search) - Citation-Aware Query Generation

#### Key Enhancements:
- **Citation-Aware Terminology**: Queries now include terms that help locate documents with proper citation metadata
- **Authority Source Prioritization**: Enhanced targeting of government, regulatory, and official investigation sources
- **Document Type Specification**: Explicit inclusion of document types (report, investigation, regulation, standard)
- **Investigation Focus**: Special emphasis on casualty reports, investigation findings, and safety bulletins

#### Citation Enhancement Terms Added:
- Investigation terms: "report", "finding", "recommendation", "analysis"
- Legal terms: "act", "regulation", "standard", "code", "convention"
- Authority terms: "USCG", "BSEE", "EPA", "IMO", "NTSB", "API"
- Document identifiers: "number", "code", "reference", "citation"

#### Examples:
```
Query: "ship accidents"
Enhanced: "maritime casualty investigation vessel collision grounding IMO casualty report"

Query: "oil spill cleanup" 
Enhanced: "oil pollution response SOPEP marine environmental emergency incident report"
```

### Model T2 (Web Search) - Authority-Focused Current Information

#### Key Enhancements:
- **Citation-Ready Source Targeting**: Queries optimized to find authoritative, citable web content
- **Official Source Focus**: Enhanced targeting of government agencies, investigation bodies, industry publications
- **Authority-Specific Terms**: Inclusion of specific organization names and official terminology
- **Source Credibility Optimization**: Queries designed to find primary and secondary authoritative sources

#### Authority Targeting Terms:
- Government agencies: "USCG report", "BSEE regulation", "EPA finding", "IMO guideline"
- Investigation bodies: "NTSB investigation", "MAIB report", "Transportation Safety Board"
- Industry publications: "Offshore Magazine", "Maritime Executive", "Oil Gas Journal"
- Official sources: "government report", "official statement", "press release"

#### Examples:
```
Query: "maritime accidents"
Enhanced: "recent ship accidents investigation 2024 NTSB maritime safety news USCG report"

Query: "oil spill incident"
Enhanced: "oil spill 2024 2025 environmental response EPA investigation cleanup report"
```

### Model 2 (Response Synthesizer) - Professional Citation Framework

#### Comprehensive Citation System:

##### 1. Citation Hierarchy (Order of Preference):
1. **Primary Sources**: Official government reports, regulatory documents, investigation findings
2. **Secondary Sources**: Industry standards, professional organization publications, peer-reviewed studies
3. **Tertiary Sources**: News reports, industry publications, expert commentary
4. **Supporting Sources**: General industry information, background context

##### 2. Content-Type Specific Citation Rules:

**Incident Reports:**
- **Format**: "According to [Authority] investigation report [Report Number, Date]..."
- **Example**: "The NTSB investigation report (MAR-24-01) found that..."
- **Fallback**: "According to [News Source], though official investigation pending..."

**Legal/Regulatory Information:**
- **Format**: "[Regulation Name] ([Authority], [Date/Number])" or "Under [Act Name] Section [X]..."
- **Example**: "Under 33 CFR 154.735, oil transfer operations must..."
- **Fallback**: "Under federal maritime regulations..."

**Technical/Industry Information:**
- **Format**: "[Standard Name] ([Organization] [Number], [Year])"
- **Example**: "According to API Standard 2350 (2012), tank venting systems should..."
- **Fallback**: "Industry best practices indicate..."

**Current Events/News:**
- **Format**: "According to [Source Name] ([Date])..."
- **Example**: "According to Maritime Executive (January 2025)..."
- **Caveat**: Add "as reported by" for unverified information

##### 3. No-Citation Scenarios (Graceful Handling):
- Use professional language: "Industry practices suggest...", "Standard procedures involve...", "Regulatory frameworks typically require..."
- Avoid forced citations or made-up references
- Focus on authoritative tone without specific attribution
- Use conditional language: "Generally", "Typically", "In most cases"

## Implementation Benefits

### Professional Use Cases:
1. **Legal Research**: Proper citation of acts, regulations, and case law
2. **Regulatory Compliance**: Accurate reference to specific requirements and standards
3. **Incident Investigation**: Professional attribution to investigation authorities
4. **Technical Documentation**: Proper reference to industry standards and codes
5. **Risk Assessment**: Credible sourcing for decision-making processes

### Quality Improvements:
- **Accuracy**: Better source identification and verification
- **Credibility**: Professional attribution standards
- **Compliance**: Meeting legal and regulatory citation requirements
- **Transparency**: Clear source identification for fact-checking
- **Reliability**: Consistent handling of authoritative vs. preliminary information

## Usage Guidelines

### When Citations Are Provided:
- Use exact format specified for content type
- Integrate naturally within sentences
- Distinguish between different authority levels
- Add appropriate caveats for preliminary information

### When Citations Aren't Available:
- Use professional, authoritative language
- Avoid forced or fabricated attributions
- Focus on general industry knowledge
- Apply appropriate conditional language

### Content Type Handling:

| Content Type | Citation Required | Format | Fallback Strategy |
|-------------|------------------|---------|------------------|
| Government Reports | Yes | Authority + Report Number + Date | Government source without specifics |
| Regulations | Yes | Regulation Number + Authority | General regulatory reference |
| Industry Standards | Preferred | Standard Number + Organization | Industry best practices |
| News/Current Events | Preferred | Source + Date | Recent reports/industry publications |
| Technical Information | Conditional | Standard + Version + Year | Technical best practices |

## Examples in Practice

### Incident Query Response:
```
User: "What caused the Deepwater Horizon accident?"

Enhanced Response:
"According to the NTSB investigation report (MAR-12-01), the Deepwater Horizon incident was caused by a series of failures including blowout preventer malfunction and cementing issues. The report, released in September 2014, identified multiple contributing factors including inadequate well design and poor decision-making under pressure. Additional findings from the Chemical Safety Board (CSB Investigation Report 2010-10-I-OS) highlighted deficiencies in the safety management system..."
```

### Regulatory Query Response:
```
User: "What are the oil transfer safety requirements?"

Enhanced Response:
"Under 33 CFR 154.735, oil transfer operations must implement specific safety procedures including pre-transfer conferences, emergency shutdown systems, and spill response equipment. The regulation, administered by the U.S. Coast Guard, requires facilities to maintain written procedures and conduct regular training. Additionally, API Standard 2003 (2008) provides industry guidance for protection against ignition sources during transfer operations..."
```

### Current Events Response:
```
User: "Recent oil spill incidents in 2024"

Enhanced Response:
"According to recent Coast Guard reports, there were several notable oil spill incidents in 2024, including a tanker collision in the Houston Ship Channel (USCG Incident Report 2024-Gulf-015) and a pipeline rupture in Louisiana. While official investigation findings are pending for most incidents, preliminary reports suggest equipment failure was a common factor. The Maritime Executive (December 2024) reported increased inspection activities following these events..."
```

## Best Practices

1. **Always Verify**: Check citations against original sources when possible
2. **Appropriate Level**: Match citation formality to context (legal vs. general information)
3. **Currency Check**: Ensure regulatory citations reference current versions
4. **Authority Respect**: Prioritize government and official sources over commercial publications
5. **Transparency**: Clearly distinguish between verified and preliminary information
6. **Professional Tone**: Maintain authoritative language even without specific citations

## Technical Implementation Notes

- Citation parsing integrated into structured text response system
- Fallback mechanisms ensure graceful degradation when sources unavailable
- Authority hierarchy automatically applied based on source type
- Professional language patterns used throughout response generation
- Content type detection drives appropriate citation format selection
