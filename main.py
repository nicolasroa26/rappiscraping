import argparse
import asyncio
import logging
import sys
import io
import webbrowser
from datetime import datetime
from pathlib import Path

Path("data/logs").mkdir(parents=True, exist_ok=True)
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[
        logging.FileHandler(
            f"data/logs/scraper_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log",
            encoding="utf-8",
        ),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("main")

from config import ADDRESSES, PLATFORMS
from scrapers.uber_eats import UberEatsScraper
from scrapers.rappi import RappiScraper
from scrapers.didi_food import DidiScraper
from analysis.analyzer import DataAnalyzer
from analysis.report import ReportGenerator


SCRAPER_MAP = {
    "uber_eats": UberEatsScraper,
    "rappi":     RappiScraper,
    "didi_food": DidiScraper,
}


async def run_platform(platform_key: int, addresses: list,
                       headless: bool, demo_mode: bool,
                       no_fallback: bool = False) -> list:
    ScraperClass = SCRAPER_MAP[platform_key]
    cfg = PLATFORMS[platform_key]
    records = []

    kwargs = dict(headless=headless, demo_mode=demo_mode)
    if platform_key == "rappi":
        kwargs["email"]    = cfg.get("email", "")
        kwargs["password"] = cfg.get("password", "")

    async with ScraperClass(**kwargs) as scraper:
        for addr in addresses:
            logger.info(f"[{cfg['display_name']}] -> {addr['zone']} ({addr['city']})")
            try:
                results = await scraper.scrape_address(addr)

                if no_fallback:
                    real = [r for r in results if r.get("scrape_status") != "demo"]
                    if real:
                        records.extend(real)
                        logger.info(f"  OK {len(real)} real records")
                    else:
                        logger.warning(f"  SKIP (scraping failed, --no-fallback active)")
                else:
                    records.extend(results)
                    real_count = sum(1 for r in results if r.get("scrape_status") != "demo")
                    demo_count = len(results) - real_count
                    if demo_count:
                        logger.info(f"  OK {real_count} real + {demo_count} demo records")
                    else:
                        logger.info(f"  OK {real_count} real records")

            except Exception as e:
                logger.error(f"  ERR {e}")

    return records


async def main_async(args):
    report_only = getattr(args, "report_only", False)
    append      = getattr(args, "append", False)
    no_fallback = getattr(args, "no_fallback", False)

    CSV_PATH    = "data/processed/results.csv"
    JSON_PATH   = "data/raw/results.json"
    REPORT_PATH = "reports/competitive_intelligence_report.html"

    if report_only:
        from pathlib import Path as P
        if not P(CSV_PATH).exists():
            print(f"No existe {CSV_PATH}. Ejecuta primero: python main.py --demo")
            return
        logger.info("Regenerando reporte desde CSV existente (sin scrapear)...")
        analyzer = DataAnalyzer.from_csv(CSV_PATH)
        report_gen = ReportGenerator(analyzer, addresses=ADDRESSES)
        report_path = report_gen.generate(REPORT_PATH)
        print(f"Reporte actualizado -> {report_path}")
        webbrowser.open(Path(report_path).resolve().as_uri())
        return

    platforms = args.platforms
    demo_mode = args.demo
    headless  = args.headless
    n_addr    = args.addresses
    addresses = ADDRESSES[:n_addr]

    mode_label = "DEMO" if demo_mode else ("LIVE (sin fallback)" if no_fallback else "LIVE")
    if append:
        mode_label += " +append"
    logger.info("=" * 60)
    logger.info("Rappi Competitive Intelligence Scraper")
    logger.info(f"  Mode      : {mode_label}")
    logger.info(f"  Platforms : {platforms}")
    logger.info(f"  Addresses : {len(addresses)}")
    logger.info(f"  Headless  : {headless}")
    logger.info("=" * 60)

    all_records = []

    if demo_mode:
        tasks = [
            run_platform(p, addresses, headless=True, demo_mode=True)
            for p in platforms
        ]
        results = await asyncio.gather(*tasks)
        for r in results:
            all_records.extend(r)
    else:
        for p in platforms:
            records = await run_platform(
                p, addresses,
                headless=headless,
                demo_mode=False,
                no_fallback=no_fallback,
            )
            all_records.extend(records)

    real_total = sum(1 for r in all_records if r.get("scrape_status") != "demo")
    demo_total = len(all_records) - real_total
    logger.info(f"\nRecords this run: {len(all_records)}  (real={real_total}, demo={demo_total})")

    if not all_records:
        logger.warning("No records collected. Nothing to save.")
        print("\nNo records collected. The scrapers were blocked or found nothing.")
        print("Try: python main.py --live --no-headless  (to debug in browser)")
        print("Or:  python main.py --demo                (for simulated data)")
        return

    analyzer = DataAnalyzer(all_records)
    csv_path  = analyzer.save_csv(CSV_PATH, append=append)
    json_path = analyzer.save_json(JSON_PATH, append=append)
    final_analyzer = DataAnalyzer.from_csv(csv_path)
    report_gen = ReportGenerator(final_analyzer, addresses=ADDRESSES)
    report_path = report_gen.generate(REPORT_PATH)

    total_in_csv = len(final_analyzer.df)
    logger.info("\n" + "=" * 60)
    logger.info("DONE")
    logger.info(f"  CSV    : {csv_path}  ({total_in_csv} total rows)")
    logger.info(f"  JSON   : {json_path}")
    logger.info(f"  Report : {report_path}")
    logger.info("=" * 60)

    print(f"\nScraping complete!")
    print(f"CSV data  -> {csv_path}  ({total_in_csv} total rows)")
    print(f"JSON raw  -> {json_path}")
    print(f"Report    -> {report_path}")
    print(f"Este run  : {len(all_records)} records  (real={real_total}, demo={demo_total})")
    webbrowser.open(Path(report_path).resolve().as_uri())


def cli():
    parser = argparse.ArgumentParser(
        description="Rappi Competitive Intelligence Scraper",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true",
                      help="Use realistic simulated data (no browser needed)")
    mode.add_argument("--live", action="store_true",
                      help="Run real Playwright scrapers")
    mode.add_argument("--report-only", dest="report_only", action="store_true",
                      help="Regenerate HTML report from existing CSV without scraping")

    parser.add_argument("--append", action="store_true",
                        help="Append new data to existing CSV instead of overwriting")
    parser.add_argument("--no-fallback", dest="no_fallback", action="store_true",
                        help="(live only) Skip addresses where scraping failed; never save simulated data")
    parser.add_argument("--platforms", nargs="+",
                        choices=list(SCRAPER_MAP.keys()),
                        default=list(SCRAPER_MAP.keys()),
                        help="Platforms to scrape (default: all)")
    parser.add_argument("--addresses", type=int, default=20,
                        help="Number of addresses to use (max 20, default: 20)")
    parser.add_argument("--headless", dest="headless", action="store_true", default=True,
                        help="Run browser headless (default: True)")
    parser.add_argument("--no-headless", dest="headless", action="store_false",
                        help="Show browser window")

    args = parser.parse_args()
    if not args.report_only:
        args.addresses = min(args.addresses, len(ADDRESSES))

    asyncio.run(main_async(args))


if __name__ == "__main__":
    cli()
