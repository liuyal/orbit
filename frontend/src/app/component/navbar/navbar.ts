import { Component, Input, ChangeDetectionStrategy } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './navbar.html',
  changeDetection: ChangeDetectionStrategy.Eager,
  styleUrls: ['./navbar.css']
})
export class NavbarComponent {
  @Input() showBackButton: boolean = false;
  @Input() backButtonText: string = 'Back';
  @Input() backButtonAction?: () => void;
  @Input() showCreateButton: boolean = false;
  @Input() createButtonAction?: () => void;
  @Input() showApiButton: boolean = false;

  handleBackClick() {
    if (this.backButtonAction) {
      this.backButtonAction();
    }
  }

  handleCreateClick() {
    if (this.createButtonAction) {
      this.createButtonAction();
    }
  }
}
