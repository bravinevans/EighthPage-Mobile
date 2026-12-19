import 'package:material_ui/material_ui.dart';
import 'package:screenplay_core/screenplay_core.dart';

class BibleScreen extends StatelessWidget {
  const BibleScreen({
    super.key,
    required this.script,
  });

  final Screenplay script;

  static String _formatSampleLine(String raw) {
    final trimmed = raw.trim();
    if (trimmed.length >= 2) {
      final startsQuote =
          trimmed.startsWith('"') || trimmed.startsWith('“');
      final endsQuote = trimmed.endsWith('"') || trimmed.endsWith('”');
      if (startsQuote && endsQuote) {
        return '“${trimmed.substring(1, trimmed.length - 1).trim()}”';
      }
    }
    return '“$trimmed”';
  }

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    final bible = ScriptBible.analyze(script);

    return DefaultTabController(
      length: 2,
      child: Scaffold(
        appBar: AppBar(
          backgroundColor: cs.surface,
          elevation: 0,
          title: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Characters & Locations',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
              ),
              Text(
                '${script.title}  •  ${bible.characters.length} Cast  •  ${bible.locations.length} Sets',
                style: TextStyle(
                  fontSize: 11,
                  color: cs.onSurface.withValues(alpha: 0.6),
                ),
              ),
            ],
          ),
          bottom: TabBar(
            labelColor: cs.primary,
            indicatorColor: cs.primary,
            tabs: [
              Tab(text: 'CHARACTERS (${bible.characters.length})'),
              Tab(text: 'LOCATIONS (${bible.locations.length})'),
            ],
          ),
        ),
        body: TabBarView(
          children: [
            bible.characters.isEmpty
                ? const Center(child: Text('No speaking characters yet.'))
                : ListView.separated(
                    padding: EdgeInsets.fromLTRB(
                      16,
                      16,
                      16,
                      16 + MediaQuery.paddingOf(context).bottom,
                    ),
                    itemCount: bible.characters.length,
                    separatorBuilder: (_, __) => const SizedBox(height: 10),
                    itemBuilder: (context, idx) {
                      final c = bible.characters[idx];
                      return Container(
                        padding: const EdgeInsets.all(14),
                        decoration: BoxDecoration(
                          color: cs.surface,
                          border: Border.all(color: cs.outline),
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              children: [
                                Expanded(
                                  child: Text(
                                    c.name,
                                    overflow: TextOverflow.ellipsis,
                                    style: const TextStyle(
                                      fontFamily: 'CourierPrime',
                                      fontWeight: FontWeight.w700,
                                      fontSize: 15,
                                    ),
                                  ),
                                ),
                                const SizedBox(width: 8),
                                Container(
                                  padding: const EdgeInsets.symmetric(
                                    horizontal: 8,
                                    vertical: 3,
                                  ),
                                  decoration: BoxDecoration(
                                    border: Border.all(color: cs.outline),
                                    borderRadius: BorderRadius.circular(4),
                                  ),
                                  child: Text(
                                    '${c.sceneCount} ${c.sceneCount == 1 ? 'scene' : 'scenes'} • ${c.dialogueBlockCount} ${c.dialogueBlockCount == 1 ? 'line' : 'lines'} • ${c.wordCount}w',
                                    style: const TextStyle(
                                      fontSize: 11,
                                      fontWeight: FontWeight.w600,
                                    ),
                                  ),
                                ),
                              ],
                            ),
                            if (c.sampleLines.isNotEmpty) ...[
                              const SizedBox(height: 8),
                              for (final line in c.sampleLines)
                                Padding(
                                  padding: const EdgeInsets.only(bottom: 4),
                                  child: Text(
                                    _formatSampleLine(line),
                                    maxLines: 2,
                                    overflow: TextOverflow.ellipsis,
                                    style: TextStyle(
                                      fontFamily: 'CourierPrime',
                                      fontSize: 12.5,
                                      color: cs.onSurface.withValues(alpha: 0.78),
                                    ),
                                  ),
                                ),
                            ],
                          ],
                        ),
                      );
                    },
                  ),
            bible.locations.isEmpty
                ? const Center(child: Text('No scene locations yet.'))
                : ListView.separated(
                    padding: EdgeInsets.fromLTRB(
                      16,
                      16,
                      16,
                      16 + MediaQuery.paddingOf(context).bottom,
                    ),
                    itemCount: bible.locations.length,
                    separatorBuilder: (_, __) => const SizedBox(height: 10),
                    itemBuilder: (context, idx) {
                      final loc = bible.locations[idx];
                      return Container(
                        padding: const EdgeInsets.all(14),
                        decoration: BoxDecoration(
                          color: cs.surface,
                          border: Border.all(color: cs.outline),
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Row(
                          children: [
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    loc.name,
                                    style: const TextStyle(
                                      fontFamily: 'CourierPrime',
                                      fontWeight: FontWeight.w700,
                                      fontSize: 14.5,
                                    ),
                                  ),
                                  if (loc.timeOfDayVariants.isNotEmpty) ...[
                                    const SizedBox(height: 4),
                                    Text(
                                      loc.timeOfDayVariants.join('  •  '),
                                      style: TextStyle(
                                        fontSize: 11.5,
                                        color: cs.onSurface.withValues(alpha: 0.65),
                                      ),
                                    ),
                                  ],
                                ],
                              ),
                            ),
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 8,
                                vertical: 4,
                              ),
                              decoration: BoxDecoration(
                                border: Border.all(color: cs.outline),
                                borderRadius: BorderRadius.circular(4),
                              ),
                              child: Text(
                                '${loc.sceneCount} ${loc.sceneCount == 1 ? 'scene' : 'scenes'}',
                                style: const TextStyle(
                                  fontSize: 11,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                            ),
                          ],
                        ),
                      );
                    },
                  ),
          ],
        ),
      ),
    );
  }
}
