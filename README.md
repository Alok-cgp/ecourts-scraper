# eCourts Case Listing Scraper

A Python script to fetch court listings from [eCourts India](https://services.ecourts.gov.in/ecourtindia_v6/).

## Features

✅ Search cases by CNR number or case details (Type/Number/Year)  
✅ Check if case is listed today or tomorrow  
✅ Display serial number and court name for listed cases  
✅ Download case PDF (if available)  
✅ Download entire cause list for today/tomorrow  
✅ Save results as JSON or text files  
✅ Command-line interface with multiple options  
✅ Proper error handling and logging  

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or extract the project:**
```bash
cd ecourts-scraper
```

2. **Create a virtual environment (recommended):**
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Usage

### Basic Examples

**Search by CNR number:**
```bash
python ecourts_scraper.py --cnr "DLNW01-123456-2023"
```

**Search by case details:**
```bash
python ecourts_scraper.py --case-type "CS" --case-number "123" --case-year "2023"
```

**Check if case is listed today:**
```bash
python ecourts_scraper.py --cnr "DLNW01-123456-2023" --today
```

**Check if case is listed tomorrow:**
```bash
python ecourts_scraper.py --case-type "CS" --case-number "123" --case-year "2023" --tomorrow
```

**Download case PDF:**
```bash
python ecourts_scraper.py --cnr "DLNW01-123456-2023" --download-pdf
```

**Download entire cause list for today:**
```bash
python ecourts_scraper.py --causelist --today
```

**Download cause list for tomorrow:**
```bash
python ecourts_scraper.py --causelist --tomorrow
```

### Advanced Options

**Specify state and district codes:**
```bash
python ecourts_scraper.py --cnr "DLNW01-123456-2023" --state-code "3" --dist-code "5" --today
```

**Change output format to text:**
```bash
python ecourts_scraper.py --cnr "DLNW01-123456-2023" --output-format txt
```

**Full example with all options:**
```bash
python ecourts_scraper.py \
  --cnr "DLNW01-123456-2023" \
  --today \
  --download-pdf \
  --state-code "1" \
  --dist-code "1" \
  --output-format json
```

## Command-Line Arguments

### Search Options
- `--cnr` - CNR number of the case
- `--case-type` - Case type (e.g., CS, CR, CRL, etc.)
- `--case-number` - Case number
- `--case-year` - Case year (e.g., 2023)

### Listing Check Options
- `--today` - Check if case is listed today
- `--tomorrow` - Check if case is listed tomorrow

### Additional Options
- `--download-pdf` - Download case PDF if available
- `--causelist` - Download entire cause list

### Location Codes
- `--state-code` - State code (default: 1)
- `--dist-code` - District code (default: 1)
- `--court-code` - Court code (default: 1)

### Output Options
- `--output-format` - Output format: json or txt (default: json)

## Output

### Console Output
The script displays:
- Case details
- Listing information (serial number, court name)
- Download status
- File save location

### File Output
Results are saved in the `output/` directory:
- `case_[id]_[timestamp].json` - Case details and listing info
- `causelist_[date]_[timestamp].json` - Complete cause list

PDFs are saved in the `downloads/` directory.

## Project Structure

```
ecourts-scraper/
├── ecourts_scraper.py    # Main script
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── output/              # JSON/text output files (auto-created)
└── downloads/           # Downloaded PDFs (auto-created)
```

## Error Handling

The script handles:
- Network errors (timeouts, connection issues)
- Invalid case details
- Missing data
- PDF download failures
- Invalid date formats

Error messages are displayed on the console with clear descriptions.

## Important Notes

1. **API Rate Limiting**: The eCourts website may have rate limits. Use reasonable delays between requests.

2. **Session Management**: The script maintains a session to handle cookies and authentication.

3. **Data Accuracy**: Always verify important information on the official eCourts website.

4. **HTML Parsing**: The actual implementation requires parsing HTML responses from eCourts. The current version provides the framework.

## Extending the Script

To fully implement the scraper, you'll need to:

1. Analyze the actual eCourts API endpoints
2. Implement proper HTML parsing using BeautifulSoup
3. Handle CAPTCHA if present
4. Add authentication if required
5. Test with real case numbers

## Troubleshooting

**Issue**: "Module not found" error  
**Solution**: Make sure you've activated the virtual environment and installed dependencies.

**Issue**: Connection timeout  
**Solution**: Check your internet connection and try again. The eCourts server may be slow.

**Issue**: Case not found  
**Solution**: Verify the CNR number or case details are correct.

## License

This project is for educational purposes. Ensure you comply with the eCourts website's terms of service.

## Contributing

Feel free to submit issues or pull requests to improve this scraper.

## Contact

For questions or issues, please create an issue in the repository.

---

**Disclaimer**: This tool is for educational and informational purposes only. Always verify critical information on the official eCourts website.