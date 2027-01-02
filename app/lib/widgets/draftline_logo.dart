import 'package:material_ui/material_ui.dart';

class EighthPageLogoMark extends StatelessWidget {
  const EighthPageLogoMark({super.key, this.size = 34});

  final double size;

  @override
  Widget build(BuildContext context) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(size * 0.22),
      child: Image.asset(
        'assets/branding/eighthpage-logo.png',
        width: size,
        height: size,
        fit: BoxFit.cover,
        errorBuilder: (_, __, ___) => Container(
          width: size,
          height: size,
          color: const Color(0xFF09090B),
          alignment: Alignment.center,
          child: Text(
            '8',
            style: TextStyle(
              color: const Color(0xFFFAFAFA),
              fontSize: size * 0.55,
              fontWeight: FontWeight.w700,
            ),
          ),
        ),
      ),
    );
  }
}
